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

## BURN-1 — обгорание половины 42 по карте зон (ART-151, вариант B-A, автор 10.12)

Прикрепить: `burn_frame.jpg` (половина 42 на синем), `burn_map.png` (зоны в той же рамке) — оба из
`sheet51/burn_nb3.py frame`, и образец `references/traces/generated/W9_burnt_edge_v1.png`. Настройки как у DOC-W.

```
BURN-1. You get three images. (1) The image with typed text on a flat blue background is a scan of the lower half of a torn office sheet - edit ONLY this image. (2) The image with flat colour zones (black, dark red, orange, green, white) is a zone map in exactly the same framing as image (1). (3) The photo of a white sheet with a burnt edge is a real reference for how burnt paper looks. Make the sheet in image (1) look as if someone set it on fire and put it out, strictly following the zone map: BLACK zones - the paper is completely burned away, the flat blue background shows there; along the border of the black zone draw a real burnt edge like in the reference: a crumbling black charred rim 1-3 mm wide, cracks, small flakes, a natural irregular outline that follows the overall shape of the black zone but not its smooth lines. DARK RED zones - heavily scorched paper, dark brown to almost black; the typed text there is lost in the darkness and must NOT be readable. ORANGE zones - paper browned by heat, uneven warm brown toning, darker towards the burned edges. GREEN zones - lightly scorched light-tan paper; the text there must stay clearly readable, exactly as it is now. WHITE zone - the torn top edge, keep exactly as it is. The transitions between zones must be smooth and natural like real heat damage: no visible zone borders, no rectangles, no light "spotlights" around words - the lighter places simply look like where the heat reached less. Do not redraw, move, retype or add any text, letters or signatures. Keep the framing, the position of the sheet, the torn top edge, the folds and the existing wear. No flames, no smoke, no ash on the blue background. Output the same framing as image (1).
```
Итог BURN-1 (r1, 10.12): вид обгорания настоящий, но карту NB3 не послушал — сгорела прямая полоса справа,
«Колдер», «семья», «Германии» читаются. Отдельная карта зон не работает → BURN-2.

## BURN-2 — тот же ожог по грубому макету (ART-151, B-A)

Прикрепить: `burn_mock.jpg` (`sheet51/burn_nb3.py mock`: сгоревшее вырезано, зоны грубо закрашены по карте) и W9.
```
BURN-2. Two images. The first is a rough digital mock-up of a partly burnt lower half of a typed office sheet on a flat blue background: the burned-away part is already cut out (blue shows there) and the scorched areas are painted as flat smooth brown and black. The second is a real photo of burnt paper - the reference for the look. Turn the mock-up into a photorealistic scan of real burnt paper. Keep exactly: the overall outline of the remaining paper (only make its burnt edge natural and irregular, with a crumbling black charred rim 1-3 mm, cracks and small curled flakes like in the reference); the torn top edge; where it is dark and where it is light. The very dark area stays almost black-brown charred paper with NO readable text. The light places with the words "в 1998-м", "за рулём", "версия" and the handwritten signature stay light tan, and those words stay clearly readable. The left margin stays moderately browned. Replace the flat paint with real heat damage: uneven toning, mottled scorch, a faint gloss of charred paper, slight cockling, natural transitions; the light places look like spots the heat reached less, not like spotlights. Do not add, redraw, move or retype any text or signature, and do not make any other words readable. Keep the framing and the position of the sheet. No flames, no smoke, no ash on the blue background. Output the same framing as the first image.
```
Итог BURN-2 (10.12): макет NB3 слушает — форма и тёмное держатся, вид настоящий. Проба r1 (макет с текстом): NB3
оставил светлым «что вёл» и «для отбора»; красная рамка BURN-2R «затемнить» не сработала (NB3 почти не тронул).
Проба r2: макет без текста в тёмной зоне (`mock` стирает его) — светлые места неровные, без «прожекторов»; но слева
бумага светлее макета, и там без наших букв видна пустая бумага. Сборка — `burn_nb3.py merge`.
Прогоны r3–r4 (10.12): NB3 расширяет светлую полосу слева примерно вдвое против макета. Поэтому в `zones` тёмное
начинается с 13 мм (было 22), макет — `burn3/`. r4: все строки в тёмном, лишних читаемых слов нет. В промпт
добавлено: «тёмное такое же большое, как в макете; светлые места не больше, чем в макете».
Прогоны r5–r6 (10.12, макет `burn3/`): в промпт добавлено «светлые места не круглые и не овальные: рваные пятна
с неровным пёстрым краем, в них заходят бурые подтёки». Светлые места стали неровными. r5 — самый чистый
(читается только лишняя одиночная «И» перед «официальная»); у r6 едва проступают «семья», «сидел», «В.:».
Сборка: у рваного края к 51 — наш лист как есть (NB3 сдвигал кромку, получалась синяя кайма).

### BURN-4 (10.12) — хаотичный рисунок нагара

Автор: «кусочки видны прям овальные… словом мы как будто выделили. Давай более хаотичный рисунок горения… другие
части текста тоже видно, они просто нечитабельные, по букве, по две». Читаются полностью: «погиб.», «в 1998-м»,
«за рулём», «версия», подпись «…арт».

Макет (`burn_nb3.py zones`, `BURN_SEED`): светлые места — шум трёх масштабов по всему тёмному (~14 %), плюс 5–7
крупных обманок 8–15 мм; нужные слова раскрываются подъёмом того же поля (овал с шумом, без прямых краёв);
запретные слова пятна обходят; прочие слова пятно открывает не больше чем на 1–2 буквы. В макете текста в
обманках нет (иначе NB3 рисует свои буквы и они двоятся с нашими) — буквы кладёт merge; в крупных обманках —
только призраком.

Промпт BURN-4 (к макету + W9):
> BURN-4. Two images. The first is a rough digital mock-up of a partly burnt lower half of a typed office sheet on a
> flat blue background: the burned-away part is already cut out (blue shows there), the scorched area is painted
> flat black-brown, and inside it there are many lighter patches of random shapes and sizes scattered all over. The
> second is a real photo of burnt paper - the reference for the look. Turn the mock-up into a photorealistic scan
> of real burnt paper. Keep exactly: the outline of the remaining paper (only make its burnt edge natural and
> irregular, with a crumbling black charred rim 1-3 mm, cracks and small curled flakes like in the reference); the
> torn top edge; the overall pattern of dark and light - every lighter patch stays where it is, about the same size
> and shape, so the scorch looks chaotic and uneven, mottled like real heat damage. The patches range from light tan
> to mid brown, each a different tone, with soft ragged edges fading into the scorch; none is a clean rectangle or a
> clean oval. Most patches show plain paper with no text - keep them without text, do not add any letters there.
> Only the words "погиб.", "в 1998-м", "за рулём", "версия", a few words around them and the handwritten signature
> are printed - keep them exactly, clearly readable, and their patches must look like any other patch, not
> highlighted. Do not add, redraw, move or retype any text or signature. Replace the flat paint with real heat
> damage: uneven toning, a faint gloss of charred paper, slight cockling, fine cracks. Keep the framing and the
> position of the sheet. No flames, no smoke, no ash on the blue background. Output the same framing as the first
> image.

Итог: s2 (`burn4_2/b4`) — хаотично, обрывки по 1–2 буквы, запретное не читается; s1 — квадратное пятно с
призрачным текстом (брак NB3). Промежуточные BURN-3 (текст в обманках оставлен в макете): буквы двоились,
целые слова в крупных пятнах читались.

### BURN-5 (10.12) — без маски, с настоящими образцами

Автор про BURN-4: «выглядит ужасно… очень artificial». Образцы реальной обгоревшей бумаги (Unsplash, свободная
лицензия) — `bunker-media/references/traces/library/burn/`: `refb_typed.jpg` (машинопись у горелого края),
`refb_ground.jpg` (обгоревший лист с текстом сквозь подпалину), `refb_stack.jpg` (не годится — пыльная пачка).
Что видно на образцах: тёмное идёт **от кромки огня плавным переходом** (чёрный край → почти чёрная обугленная,
но целая бумага → бурое → светло-коричневое → бумага), а не пятнами; текст виден сквозь лёгкую подпалину.

- **5A** — чистая половина 42 + R2 + R1, без маски, цель словами (что сгорело, что читается, что не читается).
- **5B** — то же, но вырезано только сгоревшее (`burn_nb3.py outline`).

Итог: вид естественный, но NB3 оставил читаемым **весь** текст (в т. ч. «Даррен Колдер», «сказал, что вёл он»,
«семья», «Мать»), сам сделал светлые «прожекторы» у «за рулём» и «версия»; 5A сузил лист и дописал подпись
до «НХарт»; 5B вылез за контур и исказил строки. Без карты тёмного NB3 текст не прячет.
Корень неестественности: по нашей карте читаемые слова стоят **у самой кромки огня**, а дальние строки слева
должны быть тёмными — у настоящего огня наоборот.

### BURN-6 и BURN-7 (10.12) — F-A: огонь слева и снизу (выбор автора)

Автор: «огонь идёт слева и снизу, вариант А»; BURN-5 — «весь текст читается спокойно… нереалистично».
Карта кодом (`BURN_MAP=FA` / `FB`, `burn_nb3.py frame` → `mockfa`), NB3 — макет + R2 + R1.

- **BURN-6** (`FA`): правая часть, левый край и угол сгорели; слева бумага обуглена, но цела; два светлых «пальца»
  к нужным словам. Итог: запретные не читаются, но обугливание — пятнистый «камуфляж», не как на образцах.
- **BURN-7** (`FB`): как на образцах — оставшаяся бумага светлая, у кромки узкая чёрная полоса и бурый переход,
  отдельные бурые пятна жара; текст пропадает потому, что бумага сгорела. Сгорело всё слева от линии
  `FB_LEFT` (Колдер, «сказал, что вёл он», семья, Мать, Германии, Вывод), справа — по `FA_RIGHT`; между
  «за рулём» и «версия» — обугленная перемычка. Сборка `BURN_TCAP=0` (буквы по тону бумаги NB3, без нашей карты:
  с ней на месте спрятанных букв оставались мазки). Отчёт: нужные 0,79/0,79/0,80/«…арт» 0,70; запретные — 0.
  Читаются и нейтральные обрывки («не рассказыва…», «останется межд…», «Эпизод 1998», «…что он сам»).

### BURN-8 (10.12) — проба 7, нейтрального текста чуть меньше

Автор про 7: «нравится… осталось два кусочка бумаги с нашими нужными словами… выглядит более реалистично; главное,
чтобы порванная часть вверху сохранилась; чтобы было видно меньше текста другого, буквально чуть меньше».
Форма 7 та же (`FB`, seed 2); правая кромка на строках 172–190 и 219–250 на 4–5 мм ближе к середине
(`FB_RSHIFT`: сгорели «межд…», «ляжет», «был» после «за рулём»), низ языка у'же (`FB_LEFT` 252–266: сгорели
«Эпизод 1998», «пауз.»), бурые пятна жара (тон 0,68) на 172–184 и 218–262. Пятна тоном 0,9 в макете выходили
чёрными кляксами — отвергнуто до генерации. Промпт — как BURN-7 (метка BURN-8), NB3 — макет + R2 + R1.
Итог (`burn8/a1`, `BURN_TCAP=0`): нужные 0,79/0,79/0,79/«…арт» 0,71; запретные — 0. Сгорели «б…» после «за рулём»,
«межд…», «ляжет»; «что он сам» → «что он с…»; «переносить», «ловлю», «волнах. Та» — обрывки. NB3 высветлил пятна
жара, поэтому «…пизод 1998» и «…уз. К изол…» остались видны. Сборка с нашей картой (`BURN_TCAP=1`, `a2`) прячет их,
но оставляет мутные прямоугольники на месте букв — отвергнуто.

### BURN-9 (10.12) — дожечь по аудиту

Аудит (`claude/AUDIT_2026-12-10_sheet51_42_burn.md`): на 42 читалось больше канона — «И потом? / (молчит) / …травма го…»,
«…о вёл», ответ о радио, «…пизод 1998». Автор: «давай попробуем дожечь, главное чтобы выглядело также хорошо и
реалистично». Карта `BURN_V=9` (поверх FB, seed 2): нижний край верхней полосы — под «погиб.» (`FB9_BOTTOM`, в пустом
поле слева от текста полоса глубже, чтобы не было клина); обугленная, но целая бумага (`FB9_CHAR`, тон 0,9–0,98 с
шумом) — полосой поперёк языка на строке 138, на «…о вёл» и на всём ответе о радио до «…пауз. К изол…». Промпт — как
BURN-8 + «near-black zones are paper that charred through but is still in place… brittle carbonised paper with fine
crackle… no readable text in them».
- NB3 сам дописал на угле «в 1998-…» (на месте «Эпизод 1998») и обрывки «ет, но» — выдуманный текст. Правка красной
  рамкой **BURN-9R** (`nb_region_edit.py`, три рамки: угол ответа о радио, «вёл», полоса 138; промпт: внутри рамок
  убрать все буквы, продолжить ту же поверхность) → вклейка только рамок (вне рамок средн. 1,3 уровня).
- Сборка `BURN_TCAP=char`: наши буквы гасятся по контурам `FB9_CHAR` (внутри угля NB3 оставил светлые островки — по
  тону их не отличить); красная точка на стыке рваного края и нагара приглушена (R ≤ 1,6·G + 0,12).
  Отвергнуто: закрашивать буквы NB3 на угле кодом (размывает трещины).
Итог `burn9/a5`: нужные 0,79/0,79/0,79/«…арт» 0,71; запретные 0; стык с 51 — средн. 0,04 px.
- Поправка 10.12 (автор: «баг с тонкой полоской»): вдоль всей линии разрыва над сгоревшей бумагой оставалось
  полупрозрачное волокно рваного края 42 (сборка брала его из нашего листа). Теперь `merge` оставляет только то,
  что не дальше 1,2 мм от уцелевшего куска; итог — `burn9/a6` (буквы и стык с 51 не изменились).

## Акт 11 на новом тексте A-307 (10.12, проба)

Вёрстка `layouts/11_defect_act.html` переписана по канону A-307 («Акт о неисправности»: Где / Что не так /
Срочность ☒ немедленно / Что предлагаю / Решение руководителя / Что сделано). Заполнение — принтер объекта
(паспорт бумаги), решение — рука Коула, «Что сделано» — рука Миллера. Износ — тот же кадр NB3 DOC-W2 (вариант 6):
`nb3_hybrid.py … --src act11_s1` выравнивает кадр по прежней вёрстке и вынимает её строки (призраков старого текста
нет при контрасте ×5; лишних штрихов 26–27 px). Пробы — `bunker-media/probes/doc_aging/11/v307/`:
1 — одна ручка; 2 — строка о заказе (04.10, A-278) другой, чёрной гелевой ручкой (`#mesa=2`, слой miller2).
Ждёт выбора автора.
- Автор 10.12: **вариант 2** (строка о заказе — другой ручкой); правки: зерно бумаги «как плотная бумага для
  рисования» — слабее на ~40 % (`nb3.grain` 0,6 — полоса σ < 6 px по бумаге без текста, кадр NB3 и следы вместе;
  волокно рельефа `fibre_relief` 0,55 → 0,33; замер мелкой полосы 0,0145 → 0,0088, уголки как были); крестик
  «немедленно» — от руки Миллера (контур с нажимом в вёрстке, выходит за клетку, хвостик). Итог —
  `v307/act11_A307_3` (рецепт `recipes/11.json`, вёрстка по умолчанию — вариант 2). Ждёт «принято».
- Автор 10.12 после проверки листа 51/42 в 3D: «текстура бумаги совсем еле видна — поднять на 40 %». Сделано в
  `sheet51/relief_halves.py` (`GRAIN` 1,4) на обеих половинах: мелкое зерно чистой бумаги (без текста, подписей, угля,
  нагара и бурого) — замер 0,0081 → 0,0113 на 51, 0,0057 → 0,0079 на 42; волокно рельефа ×1,4. Текст не изменился.
  Цвет до правки — `51/final/_src/`; файлы в `51/final/` перезаписаны по тем же путям.
- 10.12: на акт 11 поставлена подпись Адама — SIG-A2, ряд 3 (выбор автора через VOICE), файл
  `signatures/adam_full_A2-3.png`, паста та же #1f2f7c; в вёрстке `<img class="sig L-cole">` вместо шрифта, ширина 156 px CSS.
  Пересобрано тем же гибридом (кадр NB3 прежний, `--src`), extra_ink 26. Дрожание слов у строк Миллера сдвинулось
  на долю штриха (порядок случайных чисел). Прежний итог — `11/final/_prev_font/`.
- 10.12, после проверки в 3D: «вернуть везде текстуру бумаги как было» — акт 11 пересобран с `nb3.grain` 1,0 и
  `fibre_relief` 0,55 (мелкое зерно 0,0065 → 0,0105). Правило ART-152 об ослаблении отменено (запись в DECISIONS).

## DOC-W12 — отчёт о работах 12 (картинка 1 — чистый лист `12/act12_clean.png`; аккаунт /u/0/, 10.12)

```
DOC-W12. Image 1 is a scanned form document. Keep every letter, number, line, box, signature and handwritten word exactly as it is — do not redraw, retype, move or sharpen any text. Change only the paper: it is a few days old — it lay in a cardboard office folder and was taken out once or twice. Add light everyday wear, weaker than on a long-used sheet: gentle waviness that catches the scanner light as soft broad shading, one or two very faint soft creases (not sharp fold lines), slightly greyer right edge from hands, faintly uneven tone. A printed photo was attached to this sheet with a metal paperclip at the top edge near the left corner and later removed: leave only a faint pressed dent of the paperclip loop in the paper there, no clip, no rust, no stain. The sheet edges stay straight, cleanly cut office paper edges; corners flat or barely lifted. No new marks, no stains, no tears, no extra text. Same framing: the full sheet, flat scan, seen exactly from above.
```
- Итог DOC-W12 (10.12, /u/0/ — лимит /u/1/ кончился): текст сохранён (extra_ink 19), след скрепки у верхнего края слева
  вышел вдавленной петлёй — читается под лампой. Заломы TL-122 и тон TL-312 из рецепта убраны: давали прямую линию
  сгиба посреди листа (x≈670 px), а у 12 сгибов нет. Итог — `12/final/act12.png`.
- 11.12: автор — вмятина без скрепки непонятна. Фото к документу кладёт игра на скрепке (ART-154), поэтому лист —
  без следа: прогон DOC-W12b (тот же промпт без фразы о скрепке, «No creases, no fold lines, no dents, no paperclip
  marks»; /u/0/), extra_ink 20. Итог — `12/final/act12.png`.

## DOC-W30 — протокол 30, две страницы (картинка 1 — чистая страница `30/p1_clean.png`, `30/p2_clean.png`; /u/0/, 11.12)

```
DOC-W30-1. Image 1 is page 1 of a scanned two-page police interview transcript. Keep every letter, number, line, table border, logo and the handwritten number exactly as they are — do not redraw, retype, move or sharpen any text. Change only the paper: fresh white office paper, laser-printed about two weeks ago and kept in a case file, handled only a few times. Add: one silver metal office staple in the top-left corner, set diagonally, its centre about 9 mm from both edges, crown about 12 mm long, pressing the paper slightly around it, no rust; very light everyday wear: gentle waviness that catches the scanner light as soft broad shading, faintly uneven tone; the bottom-right corner very slightly bent — a soft small crease across that corner, about 2 cm. No other creases, no fold lines, no stains, no tears, no holes, no extra text or marks. Edges straight, cleanly cut. Same framing: the full sheet, flat scan, seen exactly from above.
```

```
DOC-W30-2. Image 1 is page 2 of a scanned two-page police interview transcript. Keep every letter, number, line and the handwritten signature exactly as they are — do not redraw, retype, move or sharpen any text. Change only the paper: fresh white office paper, laser-printed about two weeks ago and kept in a case file, handled only a few times. This page lies under page 1 and is stapled to it in the top-left corner: from the front of this page the staple shows only as two tiny slits where its legs go through the paper, set diagonally, about 12 mm apart, centre about 9 mm from both edges, with a faint pressed line between them; no staple crown visible on this page, no rust. Very light everyday wear: gentle waviness that catches the scanner light as soft broad shading, faintly uneven tone. No creases, no fold lines, no bent corners, no stains, no tears, no holes, no extra text or marks. Edges straight, cleanly cut. Same framing: the full sheet, flat scan, seen exactly from above.
```
- Итог (11.12): текст сохранён (extra_ink 28 и 29, text_ok), скоба на стр. 1, на стр. 2 — две прорези с металлом в
  них; угол стр. 1 загнут. Отверстия — `punch_holes.py --seed 3` (обе страницы одинаково). Итог — `30/final/tr30_p1|p2.png`.

## DOC-W31…W36 — протоколы 31–36, по две страницы (картинка 1 — `3X/p1_clean.png`, `p2_clean.png`; /u/0/, 11.12)

Основа — промпты DOC-W30-1 и DOC-W30-2 слово в слово, без загнутого угла (он только у 30). У стр. 2 подпись —
«the handwritten signature» (у 31 — «the pencil signature»). Вместо угла — своя мелочь (WEAR: по одной на протокол):

| Протокол | Стр. | Добавка в промпт |
|---|---|---|
| 31 Моро (снято автором 11.12, FIX-31-2) | 2 | «The woman who signed it in soft pencil left one faint grey graphite fingerprint on the paper just to the right of the signature line: a light, partly transparent smudge about 12 mm across showing a few fingerprint ridges, not touching any text.» |
| 32 Пирс | 1 | «Before they were stapled, the pages were held by a paperclip: at the top edge, about 7 cm from the left edge, leave the faint pressed mark of that paperclip — a slim rounded loop shape about 3 cm long going down from the top edge, slightly embossed and catching the scanner light, no colour, no rust, the paperclip itself is gone.» |
| 33 Сато | 1 | «One small tear in the right edge of the sheet, about halfway down: a short nick about 4 mm deep going into the blank margin, its torn paper fibres a little lifted and catching the light, not reaching any text.» |
| 34 Силва | 1 и 2 | «The office laser printer left a defect: one very pale grey toner streak running straight down the whole height of the page in the blank left margin, about 17 mm from the left edge, about 2 mm wide, slightly uneven and broken in places, very faint, never touching any text.» |
| 35 Уолш | 1 | «The paper around the staple is slightly torn, as if the pages were once pulled apart: a short tear about 3 mm long from one staple leg towards the corner, the paper there a little lifted and wrinkled.» (скоба — без «pressing the paper») |
| 36 Харт | 1 | «The sheet was once slid across a desk: along the bottom edge, in the left half, a soft faint grey scuff — a rubbed band about 8 mm high and 8 cm long, lighter towards its ends, only in the blank bottom margin, not touching any text.» |

Опыт прогона: четыре вкладки разом — часть ответов пустые («Called a connector», без картинки) или «Model isn't
available»; две вкладки — без сбоев. Картинка в фоновой вкладке грузится, только когда вкладку показать (снимок экрана).
Итог — `3X/final/tr3X_p1|p2.png` (+ `_lit`, `_height`, `_normal`, `_on_desk.jpg`); отверстия `punch_holes.py --seed 3`.
13.12 (A-323): у 33 стр. 2 сменилась одна реплика — `nb3_hybrid.py … --src` по тому же кадру NB3, в принятый лист вклеена только эта
полоса, затем `wear_add.py … 33_p2`; прежнее — `33/old_A306/`.
Проверка текста: extra_ink у 34-1 — 181 (полоса тонера и скоба, текст наш), у остальных ≤ 84.

**FIX-31-2 (11.12).** Автор: Лея подписывает ручкой, не карандашом, отпечаток графита лишний. Отпечаток убран красной
рамкой (`nb_region_edit.py`, рамка 890,360,1080,580 на `31/nb3_DOC-W31-2_1.jpg` → `31/nb3_DOC-W31-2_2.png`; вне рамки
средн. 1,7 из 255). Промпт: «FIX-31-2. Image 1 is a scanned page with one red rectangle drawn on it. Only inside the red
rectangle: remove the grey fingerprint completely, so that area is plain blank white office paper with the same faint paper
texture, tone and soft scanner shading as the paper right around it. Remove the red rectangle itself. Outside the red
rectangle change nothing at all: every letter, line, signature and every bit of paper stays exactly as it is, same framing,
same size.» У протокола 31 своей мелочи теперь нет.

## DOC-W10 — акт приёмки 10 (картинка 1 — чистый лист `10/act10_clean.png`, картинка 2 — референс износа ref_doc_07; 11.12)

Автор 11.12: «ближе к износу референса ref_doc_07, просто не так сильно». Из референса — неровный тон, края темнее,
мягко загнутый угол, лёгкие потёртости; круг от кружки, планшет, скрепку и ручку — не брать (лист в папке инженера,
на стол в технической не попадал, ART-150).

```
DOC-W10. Image 1 is a scanned form document. Keep every letter, number, line, table border, tick mark and signature exactly as it is — do not redraw, retype, move or sharpen any text. Change only the paper. Image 2 is a reference for the kind of paper ageing only — take from it the uneven, slightly greyed paper tone, the softly darker edges and the gently curled corner, but about half as strong: this sheet is two weeks old, it lay at the bottom of a cardboard office folder and was taken out with other sheets several times. Add: soft waviness that catches the scanner light as broad shading, faintly uneven greyish tone across the sheet, edges a little darker and greyer from hands (more along the right edge), the top right corner softly curled up a little, a few faint scuffs and one or two very soft creases (not sharp fold lines). Do not take anything else from image 2: no clipboard, no clip, no pen, no coffee ring, no stains, no handwriting, no stamp. No tears, no holes, no new marks, no extra text. Same framing as image 1: the full sheet, flat scan, seen exactly from above.
```
- Итог DOC-W10 (11.12, /u/1/): кадр `10/nb3_DOC-W10_1.jpg` 1696 × 2398 — серый неровный тон, загнутый верхний правый
  угол, мягкая волна; круга, планшета, пятен нет. Гибрид `nb3_hybrid.py recipes/10.json r10_c …` → `10/act10_w1.png`:
  «лишние штрихи» 926 px — только нижняя линия бланка стала толще на затемнённом крае (полоски по 1 px), новых знаков
  нет. Отверстия — `punch_holes.py --seed 1` → `10/final/act10.png`. Вариант 2 ближе к референсу — кодом поверх:
  края темнее (справа сильнее, −10 %), мягкие пятна тона (±3,5 %), чуть теплее → `10/final/act10_v2_tone.png`.
  Сравнение 1 / 2 / референс — `.preview/docs-tech-psych/act10_wear_1_2_ref3.jpg`. Ждёт выбора автора.
- Правка по автору (11.12): «шум общий делает бумагу грязной и тёмной — убрать; загиб мельче».
  Загиб — красной рамкой (`nb_region_edit.py`, рамка 1400,0,1695,300 в кадре NB3; промпт DOC-W10c: «curl much
  smaller, about 1.5 cm, soft shadow under it») → `10/nb3_DOC-W10c_paste.png`. Гибрид по нему → `10/act10_w2.png`.
  Тон и пятна — `design/tools/doc_aging/paper_clean.py act10_w2.png act10_clean.png act10_w2c.png --keep
  1400,0,1588,260`: пятна σ 2–60 px ×0,25, крупный тон σ 150 ×0,3, волокно как было; в зоне загиба — только сам загиб
  и тень. Средний тон пустой бумаги 225 → 240. Отверстия → `10/final/act10_c.png`.
- Автор (11.12): «первый вариант нравится» — бумага как дал NB3, без чистки тона (paper_clean не применяем).
  Предложен тот же вид с мелким загибом: `10/act10_w2.png` → отверстия → `10/final/act10_s.png`. Ждёт подтверждения.
- Автор 11.12: «2, маленький загиб» → бумага варианта 1 (NB3 без чистки) с мелким загибом. Пересборка с рукой
  Дэна («нет», «30.09», HW-D3b): `nb3_hybrid.py recipes/10.json r10_d … act10_w3.png --nb3 nb3_DOC-W10c_paste.png
  --src r10_c` → отверстия → **`10/final/act10.png`**. Прежние: `final/_prev_bigcurl/` (большой загиб, шрифт),
  `final/_prev_font/` (маленький загиб, шрифт), пробы чистки — `final/_probes/`. «Лишние штрихи» 925 px — те же
  утолщения линий бланка в кадре NB3, что в варианте 1; новых знаков и следов шрифта нет (проверено крупно).
- Автор 11.12: «Принимаю» — акт 10 принят в виде `10/final/act10.png`.

## DOC-W18 — лист 18, отрывной блок офиса (12.12, /u/0/)

Картинка 1 — чистая вёрстка `f18_clean.jpg` (печать тёмно-серая, рука HW-O1). Промпт: все печатные и рукописные
знаки оставить как есть; поменять только бумагу — тонкая дешёвая бумага блока, чуть тёплая; **верхний край — отрыв от
клеевого края блока** (неровный, тонкая полоска засохшего клея, волокна), остальные края ровные; лёгкая волна, угол
справа внизу чуть серее; без пятен, сгибов, отверстий, скоб. Кадр `18/nb3_DOC-W18_1.jpg` → гибрид
`nb3_hybrid.py recipes/18.json r18_c … f18_w1.png` (лишних штрихов 2 px) → **`18/final/f18.png`**. Отверстий нет: лист
блока не подшивали.
- Автор 12.12: «принимается» — лист 18 принят в виде `18/final/f18.png`.

## R19 — чек такси из кармана (лист 19), 12.12.2026

Вход — `layouts/19_taxi_receipt.html` → `receipt_dotify.py` (плоский чек, вид принят автором 12.12). NB3, 2K, Images only,
Opaque, без поиска, аккаунт ULTRA в профиле Chrome Beta. Образцы вида — `references/docs/19_taxi/` (в NB3 не давались).

- **R19-2** → `19/nb3_R19-2_1.jpg`. Смят и расправлен, мелкие складки. Текст цел, но строки ровные, печать выглядит
  наложенной поверх складок.
- **R19-3** → `19/nb3_R19-3_1.jpg`. Суть промпта: «squeezed into a tight ball, then unfolded and roughly smoothed; hundreds
  of fine sharp creases, flat facets, one hard fold across the middle and one lengthwise (folded in four); edges wavy, one
  corner bent; **the print is physically part of the paper** — lines bend and shift at every crease, header block cracked
  with pale lines where the coating rubbed off; keep the wording EXACTLY…; soft low side light from the upper left».
  Печать ломается на сгибах, шапка потёрта на рёбрах. Текст сверен глазами в 100 %: все строки совпадают.
- Автор 13.12: берём R19-3, но края сверху и снизу — рваные («сейчас как будто супер ровно вырезанный»).
- **R19-4** → `19/nb3_R19-4_1.jpg` (правка R19-3, 2K). Брак: оторван кусок чёрной шапки и «О» в «ОПЛАТА», внизу справа
  дорисованы лишние знаки, волокна толстые, как у картона. Взят только верх справа (потёртые зубцы).
- **R19-5** → `19/nb3_R19-5_1.jpg`. Суть промпта: менять только контур короткого края; разрыв идёт по пустому полю под
  двойной линией — слева выше, в середине провис, один надрыв вверх, уголок справа загнут; «very thin thermal till paper,
  thin as tissue: crisp torn edge, hair-thin whitish line, NOT a thick fluffy cardboard tear». Низ и верх слева хорошие;
  верх справа — дырки, как от блокнотной пружины (брак).
- Сборка: `design/tools/doc_aging/receipt_edges.py` → **`19/r19_torn_w1.png`** (1792×2390): середина — R19-3 без изменений,
  низ и верх слева — R19-5, верх справа — R19-4. Образец края — `references/docs/19_taxi/ref19_torn_bottom_edge.jpg`.
  Текст сверен в 100 %.
- Автор 13.12: «Принимаю». Итог — `receipt_final.py r19_torn_w1.png 19/final`: **`19/final/r19.png`** (прозрачный фон,
  ворсинки разрыва целы, пиксели листа как у принятого кадра; 80 мм = 999 px), `_height`, `_normal`, `_lit`. Рельеф нарочно
  слабый: складки уже в цвете; сильный делал бумагу гипсовой, интегрирование тени давало косые полосы.

## E46 — конверт Кейт (46), 13.12.2026

Порядок, итог и брак — `design/documents/voice/drafts/46_kate_envelope.md`. Что сработало: лицо — чистая генерация с
запретом «no inner frame, no rectangle, no border lines»; оборот — лицо картинкой 1 и плоская схема картинкой 2
(«only a flat layout scheme: use it for the exact outline and proportions, not for the look»). Без схемы модель делает
корпус ниже лица. «Pressed step / rectangle inside» модель рисует вложенной карточкой — след внутри ставит
`compose46.py`.

### EV — выбор вида конверта (13.12, белый A2 отклонён)

NB3, 2K, новый чат на каждый, без образцов. Общая рамка: `Photo from straight above, flat lay on a plain dark warm-grey
matte surface, landscape 4:3 frame: two views of one and the same real envelope, side by side, same size … moderate wear
only. Soft daylight from the upper left, natural camera photo, real paper texture, sharp all over.` Внутри — сам конверт:
EV-A1 ирландская авиапочта C5; EV-A2 кремовый с подкладкой в синий цветок; EV-B1 крафт, two round fibre paper discs, brass
eyelet, waxed cotton string in a figure of eight; EV-B2 крафт 6 × 9, two-prong tin clasp; EV-C1 больничный бланк «ЛИЧНЫЕ
ВЕЩИ ПАЦИЕНТА / Пациент / Палата / Дата / Принял». Все пять — с первого раза. Дата — HW-KE1 поверх (`env46_variants.py`).

**Износ B1 (EV-W1…W4).** Образец — `EV-B1_clean.jpg` (лишний верхний хвостик шнурка убран `env46_string.py`: модель его
копировала). Рамка: `Image 1 shows a kraft string-and-button envelope when it was new … Photograph the very same envelope a
year later, same framing, same two views …`. W2 — слабо, брак (перегиб только на лице). Сработало: «completely different
paper surface from Image 1», «at the same place on BOTH views», «also shows on the front view at the mirrored places».
W3 — `short strips of white cotton surgical adhesive tape, hand torn ends, fine woven cloth texture, wrapped around the edge`.

**Открытый оборот (EV-O1, взят).** Образцы: кадр EV-W4 (PHOTO) и схема пропорций (SCHEME). Загрузка двух файлов может
поменять порядок — называть картинки «PHOTO» и «SCHEME», не номерами. EV-O2 (правка «lifted edge, dark shadow») — брак:
добавлена рваная полоса; глубина и след листа — кодом (`env46_open.py`).

## W20 / HW-C2 — лента принтера узла связи (лист 20), 13.12.2026

Аккаунт ULTRA. Вход W20 — плоский чертёж пустого листа 241 × 140 мм с отверстиями на сером; текста в кадр не давали.

- **W20-1** (4K) — брак: слова «yellowed», «old box» дали пергамент, «corner curls» — закрученный угол.
- **W20-2** (4K) → `20/nb3_W20-2.jpg`, взят. Суть: «honest evidence photograph of that real sheet, two weeks old… cheap thin
  white 60 gsm computer paper, the same tone in the centre and at the edges, NOT yellowed, NOT parchment, NOT vintage prop
  paper; torn along the factory micro-perforation…; a short tear into one sprocket hole; gently wavy; folded once in half and
  opened; a few handling creases at the right edge; completely blank». Отпечатки пальцев больше не просить: рисует узор линий.
- **W20-3** (4K, тот же чат) → `20/nb3_W20-3.jpg`: «add one small blank sticky note 51 x 38 mm, pale muted yellow… lower edge
  lifts a little, thin soft shadow». Лист при этом чуть поплыл — берётся только бумажка с тенью.
- **HW-C2** (2K) → `hand/nb3_HW-C2.jpg`: образец — номера кассет HW-K1 и подписи SIG-C1; четыре строки, три блока; взят верхний.
- **HW-C3** (2K) → `hand/nb3_HW-C3.jpg`: образец — блок HW-C2, вторая строка «Весь журнал — на диске,»; взят верхний блок (в нижнем
  выцвело «на диске»).
- **HW-C4, C5, C6** (4K) → `hand/nb3_HW-C4.jpg` … `C6`: строки протокола 28 рукой Коннора. Больше шести коротких строк в одном
  кадре — модель смазывает слова (C4: «Техническая», «Радиопост»); по 5–6 строк с большими промежутками — чисто.

## N23-1…3 (13.12.2026, AI Studio ULTRA, 2K) — лист 23, рисунок и подпись эксперта

N23-1: рабочий рисунок эксперта по металлу одной тёмно-синей ручкой, образцы — вырезки 24-06 (плита) и 24-07 (хомут); слева плита с
штриховкой старой трещины, справа хомут с оборванной полосой, четыре подписи. ❌ стрелка вдоль полосы. N23-2 (в том же чате): заменить только
стрелку — поперёк полосы, спереди снизу, подпись «нагрузка сбоку» ✅. N23-3: шесть подписей «Р. Ньюмен» той же рукой, взята № 3.

## W23-1, S23-1 (13.12.2026, AI Studio ULTRA) — лист 23, бумага и тиснёная печать

W23-1 (4K): чистый лист плотной гладкой бумаги 100 г сверху на сером фоне; мягкая горизонтальная волна от валика машинки, один замятый
угол; без текста, отверстий, пятен и желтизны ✅ (волна ослаблена кодом до 0,85). S23-1 (2K): Image 1 — чертёж `seal_art.png`; слепое тиснение
без краски на белой бумаге, геометрия и буквы точно по чертежу, справа внизу прижато слабее, свет слева сверху ✅ — буквы верные, в лист
взято отношением яркости, высота — с чертежа.

## W23-2, W23-3 (13.12.2026, AI Studio ULTRA, 4K) — лист 23, лёгкий износ бумаги

Image 1 — `nb3_W23-1.jpg`: тот же лист, края, волна и угол, меняется только поверхность. **W23-2** — брак: «outer 1–2 cm greyer» дало ровную
рамку по периметру, «rub marks» — тёмные волоски, тон местами розовый. **W23-3** (тот же чат) ✅: «there must be no band and no frame at all…
gradually and irregularly duller towards the edges, in soft broken patches; two or three long, faint, soft handling creases… seen only as light
and shade, not as dark lines; a very faint dusty grey rubbed look». Розовый оттенок остался — в сборку берётся только яркость.

## W30-1…4 (13.12.2026, AI Studio ULTRA, 4K) — износ бумаги протоколов 30–36

Image 1 — `nb3_W23-3.jpg` в сером, как мера силы износа; просьба — другой чистый лист 80 г из того же дела, тот же свет и место в кадре,
заломы свои («NOT copied from image 1»), запреты прежние (рамка, пятна, волоски, розовый, жёлтый). W30-1 — угол справа вверху и
длинный залом снизу справа ✅; W30-2 — изогнутый залом в правой трети, две вмятины ✅; W30-3 — длинный залом через левый верхний угол ✅,
❌ приметная серповидная вмятина у середины (убрана кодом); W30-4 — два залома веером от нижнего края ✅ (лист вышел белее — тон берётся не из кадра).
Файлы — `bunker-media/probes/doc_aging/paper_worn/`. В лист идут по два кадра: главный (степень 0,8) и тихий (0,35), со своими поворотами.

## NB41 — блокнот Мики (41), выбор вида, 13.12.2026

ULTRA, 2K, Images only, Opaque, без поиска, новый чат на каждый, без образцов; с первого раза (A1 — со второго). После «same
scale» в запуске добавлено «filling most of the frame».

```
NB41-B1. Photo from straight above, flat lay on a plain dark warm-grey matte surface, landscape 4:3 frame: two views of one and the same real pocket notebook, side by side, same scale. Left: the notebook closed, front cover. Right: the same notebook lying open at a blank spread, both pages printed with a fine pale blue-grey 5 mm square grid, no writing on the pages. A slim tall Japanese surveyor's field book, 9.5 x 16 cm portrait, side bound: stiff dark bottle-green cloth-grained board cover with a narrow darker cloth spine, a thin blind-embossed frame line and a tiny gold-foil surveyor's star in the middle. A narrow flat red ribbon marker hangs out from the bottom. Smooth white pages. The notebook is about two weeks in use, carried in a pocket: light wear only, slightly soft corners. The pages are completely blank except for the printed grid. No lettering, no logo, no brand, no numbers anywhere. Nothing else in the frame: no pen, no hands. Soft daylight from the upper left, real camera photograph of 2009, natural colours, real paper and cover texture, sharp all over.
```

```
NB41-B2. Photo from straight above, flat lay on a plain dark warm-grey matte surface, landscape 4:3 frame: two views of one and the same real pocket notebook, side by side, same scale. Left: the notebook closed, front cover. Right: the same notebook lying open at a blank spread, both pages printed with a fine pale blue-grey 5 mm square grid, no writing on the pages. A small American composition book, 10.5 x 14.8 cm portrait, side bound: stiff cardboard cover with the classic black-and-white marbled speckle pattern, black cloth tape spine, rounded corners, an empty white label panel in the upper middle of the cover. Over the label and the marbling somebody absent-mindedly drew with a blue ballpoint pen rings on water: several sets of concentric circles, as from stones thrown into a pond, some overlapping, pressed hard, uneven, drawn over many idle minutes. Off-white pages, sewn in the middle. The notebook is about two weeks in use, carried in a pocket: light wear only, slightly soft corners. The pages are completely blank except for the printed grid. No lettering, no logo, no brand, no numbers anywhere. Nothing else in the frame: no pen, no hands. Soft daylight from the upper left, real camera photograph of 2009, natural colours, real paper and cover texture, sharp all over.
```

```
NB41-C1. Photo from straight above, flat lay on a plain dark warm-grey matte surface, landscape 4:3 frame: two views of one and the same real pocket notebook, side by side, same scale. Left: the notebook closed, front cover. Right: the same notebook lying open at a blank spread, both pages printed with a fine pale blue-grey 5 mm square grid, no writing on the pages. A French-style top-stapled pad, 10.5 x 14.8 cm portrait: bright orange coated card cover that folds over the top edge, with three crisp parallel score lines at the fold and a single brass staple; a stiff grey cardboard back. The cover has been folded back so many times that the score lines are whitish and cracked. In the open view the orange cover is folded up over the top and one large blank grid page is visible. Pale lavender grid on white paper, thick block of 96 sheets. The notebook is about two weeks in use, carried in a pocket: light wear only, slightly soft corners. The pages are completely blank except for the printed grid. No lettering, no logo, no brand, no numbers anywhere. Nothing else in the frame: no pen, no hands. Soft daylight from the upper left, real camera photograph of 2009, natural colours, real paper and cover texture, sharp all over.
```

```
NB41-C2. Photo from straight above, flat lay on a plain dark warm-grey matte surface, landscape 4:3 frame: two views of one and the same real pocket notebook, side by side, same scale. Left: the notebook closed, front cover. Right: the same notebook lying open at a blank spread, both pages printed with a fine pale blue-grey 5 mm square grid, no writing on the pages. A cheap cheerful drugstore notebook for a schoolgirl, 10.5 x 14.8 cm portrait, with a white metal double-ring wire binding along the left side: glossy card cover in mint green with a silly illustrated orange cat in a raincoat sitting under an umbrella, simple flat printed picture, slightly misregistered cheap printing, rounded corners. White pages. The notebook is about two weeks in use, carried in a pocket: light wear only, slightly soft corners. The pages are completely blank except for the printed grid. No lettering, no logo, no brand, no numbers anywhere. Nothing else in the frame: no pen, no hands. Soft daylight from the upper left, real camera photograph of 2009, natural colours, real paper and cover texture, sharp all over.
```

A1 (файл `nb3_NB41-A2.jpg`) — правка в чате первого кадра: `It was peeled off in a hurry: where a rectangular paper sticker the size of a
business card used to be, a rough patch remains stuck askew … thin torn layers of white paper fibre, a strip of faded red print at
one edge with nothing readable, grey grubby glue, fingernail scratches around it`.

## NW41 — блокнот Мики (41), три износа дизайна A1, 13.12.2026

ULTRA, 2K, Images only, Opaque, без поиска; Image 1 — `nb3_NB41-A2.jpg` (дизайн A1), новый чат на каждый, правки — в том же чате.
Первый заход оставил от наклейки серый «туман»; помогло назвать остатки отдельными островками бумаги. Резинку пришлось
описывать как кольцо вокруг всего блокнота: иначе концы «выходят» из обложки. Вырезы от резинки (W3) — брак, убраны.

```
NW41-W1. Image 1 shows a small black top-opening reporter's notebook with a peeled-off sticker on the cover. Photograph the very same notebook again: same framing from straight above, same two views (closed on the left, open flipped upward on the right), same size and place, same dark warm-grey surface, same soft daylight from the upper left. This is how it looks after a few weeks of calm daily use: the oilcloth cover is polished shiny where the thumb holds it, the four corners and the edges are rubbed to dull grey, fine hairline scratches, the elastic band a little slack. The page block: the first fifteen sheets are handled, their lower corners slightly rounded, darker and lifted, the rest of the block clean and tight. The old sticker patch: only thin torn layers of white paper fibre and a narrow strip of faded red print with nothing readable, flattened and greyed at the edges by rubbing, clean real torn paper, no black smears or brushed paint over it. The open pages are blank cream grid paper. No lettering, no numbers, no logo, no pen, no hands, no stains. Real camera photograph of 2009, sharp all over, real material texture.
```

```
NW41-W1b. Keep everything in this photo exactly as it is, change only the remains of the sticker on the cover. Remove the whole grey-white cloudy smear. The sticker tore when it was peeled off with fingernails, so what is left are three or four separate thin islands of white paper with crisp ragged torn edges: one along the left side still carrying a narrow strip of faded red print, one small corner piece at the upper left, one long sliver at the lower right. Between the islands the black oilcloth is bare, only a little duller, with a thin dried yellowish glue film and a few fingernail scratches. No smears, no fog, no chalk, no paint, no readable print.
```

```
NW41-W2. Image 1 shows a small black top-opening reporter's notebook with a peeled-off sticker on the cover. Photograph the very same notebook again: same framing from straight above, same two views (closed on the left, open flipped upward on the right), same size and place, same dark warm-grey surface, same soft daylight from the upper left. Now it has lived for weeks in the front pouch pocket of a hoodie, slept on and sat on: completely different condition from Image 1. The cover is warped and bowed, with one long soft diagonal crease across the lower right part where it was bent, the oilcloth cracked to a thin pale line along the crease; the corners are crushed, bent and delaminated so that grey board layers show; the elastic band is stretched out, wavy and loose, hanging past the edge; the page block is swollen, its edges uneven and wavy, the first fifteen sheets with curled, dog-eared lower corners. The same bend continues through the open pages on the right as a soft crease. Bits of grey-black cotton lint cling to the glue of the old sticker patch. The old sticker patch: thin torn layers of white paper fibre and a narrow strip of faded red print with nothing readable, rubbed and greyed, real torn paper, no brushed paint. The open pages are blank cream grid paper. No lettering, no numbers, no logo, no pen, no hands, no liquid stains. Real camera photograph of 2009, sharp all over, real material texture.
```

```
NW41-W2b. Keep everything in this photo exactly as it is, change only two things on the closed notebook. First, the elastic band: it is one closed loop fixed to the back cover, so it must come round the left edge, cross the cover and go round the right edge to the back; it is overstretched and lies slack in a lazy wave, but no end of it lies on the cover and nothing comes out of the cover. Second, the remains of the sticker: remove the whole grey-white cloudy smear. The sticker tore when it was peeled off with fingernails, so what is left are three or four separate thin islands of white paper with crisp ragged torn edges: one along the left side still carrying a narrow strip of faded red print, one small corner piece at the upper left, one long sliver at the lower right. Between the islands the black oilcloth is bare, only a little duller, with a thin dried yellowish glue film holding a few bits of grey lint, and a few fingernail scratches. No smears, no fog, no chalk, no paint, no readable print.
```

```
NW41-W2c. Keep everything in this photo exactly as it is, change only the elastic band on the closed notebook. Now it looks as if it were threaded through slots in the cover, which is wrong. The band goes around the whole notebook like in Image 1: it crosses the full width of the cover from the left outer edge to the right outer edge, wraps over both side edges and disappears behind the notebook, slightly overlapping the grey background on both sides. There are no slots and no ends on the cover. It is old and overstretched, so between the two edges it sags downward a little in the middle and is slightly twisted once. The diagonal crease of the cover continues under the band.
```

```
NW41-W3. Image 1 shows a small black top-opening reporter's notebook with a peeled-off sticker on the cover. Photograph the very same notebook again: same framing from straight above, same two views (closed on the left, open flipped upward on the right), same size and place, same dark warm-grey surface, same soft daylight from the upper left. It shows how its owner, a nervous fast writer, treats it. The elastic band has snapped once and is tied together again with a small tight double knot near the right edge, its two frayed ends sticking out; because it is shorter now, it bites into the cover and has cut a small notch into each side edge of the page block. A ballpoint pen was always pushed under the band, so a long narrow pen-shaped dent is pressed into the oilcloth lengthwise along the right side of the cover, with a few short blue ballpoint nicks at its end where the pen was pushed in without looking. Corners rubbed grey, the lower corners of the first fifteen sheets rounded and lifted from fast flipping. The two notches from the band are also visible on the side edges of the open pages. The old sticker patch: thin torn layers of white paper fibre and a narrow strip of faded red print with nothing readable, real torn paper, no brushed paint. The open pages are blank cream grid paper. No pen in the picture, no lettering, no numbers, no logo, no hands, no stains. Real camera photograph of 2009, sharp all over, real material texture.
```

```
NW41-W3b. Keep everything in this photo exactly as it is, change only the remains of the sticker on the cover. Remove the whole grey-white cloudy smear. The sticker tore when it was peeled off with fingernails, so what is left are three or four separate thin islands of white paper with crisp ragged torn edges: one along the left side still carrying a narrow strip of faded red print, one small corner piece at the upper left, one long sliver at the lower right. Between the islands the black oilcloth is bare, only a little duller, with a thin dried yellowish glue film and a few fingernail scratches. No smears, no fog, no chalk, no paint, no readable print.
```

```
NW41-W3c. Keep everything in this photo exactly as it is, change only two things. First, remove all the notches: the side edges of the black cover and the side edges of the open pages are straight and whole, with no cuts, no bites and no gaps anywhere. Second, the knot on the elastic band: not a bow and no loops, only one small hard double knot of the flat elastic, with two short frayed ends about five millimetres long; the band is flat, the same width on both sides of the knot, pulled tight across the cover and wrapping over both side edges to the back. Keep the long pen-shaped dent on the right side of the cover and the few short blue ballpoint nicks.
```

## NF41 — блокнот Мики (41): чистовой вид и чистые страницы, 13.12.2026

ULTRA, 2K, Images only, Opaque. Image 1 — W3, Image 2 — уголки W2; P1 и P2 — следующими репликами в том же чате. В кадрах страниц
модель вставила лишний узкий ряд клеток (34 px) — вырезан в `nb41_pages.py`, там же смягчены чёрные штрихи в загнутом углу.

```
NF41-1. Image 1 is the photo to keep: the closed black notebook on the left with the peeled sticker, the pen dent, the blue pen nicks and the knotted elastic stays exactly as it is, same framing, same light. Change only the open notebook on the right: give its lower page block the worn bottom corners shown in Image 2 (a close-up of the bottom edge of another copy): both bottom corners of the first fifteen sheets are crumpled, dog-eared and folded over in layers, soft and slightly grey from fingers, the sheets under them fan out a little at the bottom edge and the left edge, the block is slightly swollen. The grid lines follow the folded paper. The upper page and the cover boards stay as in Image 1. The pages stay blank. No lettering, no pen, no hands. Real camera photograph, sharp all over, full real detail of oilcloth, paper fibre and elastic at high resolution.
```

```
NF41-P1. Now move the camera close to the open notebook on the right of this photo, straight above, portrait 3:4 frame. The lower page fills the frame: the whole page with its four edges is visible, above it the fold and only a narrow strip of the upper page, around it a narrow border of black cover and the dark grey surface. Same notebook, same light, same worn bottom corners: dog-eared, crumpled, folded over in layers, the sheets underneath fanning out. Real cream paper seen close: fine fibre, slight waviness, very light grey finger marks near the bottom corners only. The printed pale grey-blue 5 mm grid is perfectly regular and straight: exactly 18 squares across the width of the page. The page is blank: no writing, no marks, no lettering, no pen, no hands. Real camera photograph, sharp all over.
```

```
NF41-P2. The same camera position, same framing, same light, same notebook, but now several sheets further on: another page is on top. Its bottom corners are worn differently: the left corner has one larger soft dog-ear that was folded and smoothed back flat again, leaving a clear diagonal crease; the right corner is only curled and rounded with two short creases. Other small waves in the paper. The printed grid is perfectly regular: every row and every column has the same height and width over the whole page, no extra lines, no double lines, no narrow rows. On the folded corners the grid lines stay thin and pale, no black scribbles. The page is blank: no writing, no marks, no pen, no hands. Real camera photograph, sharp all over.
```

## HW-C7…HW-C9 — строки ярлыков личных вещей, рука Коннора, 16.12.2026

Файлы `hand/nb3_HW-C7.jpg` … `nb3_HW-C9.jpg`, буквы сверены. Промпты и сборка — `design/documents/tech/prompts_46_bag.md`.
