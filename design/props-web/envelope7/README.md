# Конверт «Прил. 7 · Сервер VL-31» — наброски вида (16.12.2026)

Этап B комнаты следователя («картон и бумага по одной»). Это варианты вида, не карты и не модель. Ждёт выбора автора.

## Канон

- Файл игрока 52: «Плотный бумажный конверт, заклеен; на лицевой стороне маркером: „Прил. 7 · Сервер VL-31“. Внутри
  прощупывается диск в бумажном кармане». Дело № 09-1128, коробка архива.
- 01 §11 п. 16 (A-272): в конверте диск — выгрузка бюро с изъятой электроники объекта; диск — в дисковод компьютера следователя.
- Игра (только чтение): `game/…/hold/serverDisc.tsx` — заклеенный конверт, клапан тянут вверх (OG-B), в руках диск;
  `room/decor.ts` — конверт 162 × 114 мм, крафт. Диск сделан: `desk-demo/NOTES.md`, итерация 38.
- Надпись маркером — рука Коннора (HANDS.md: принята, чёрная). На набросках — рука генератора.

## Находка по размеру

Конверт игры 162 × 114 мм (C6) диск не вмещает: диск 120 мм, бумажный карман 125 × 125 мм. Настоящий размер — от 130 мм по
короткой стороне: 152 × 229 мм (6 × 9 дюймов) или 162 × 229 мм (C5; таким в игре нарисован конверт эпилога), либо квадрат 140 мм.
На набросках E1, E2, E4 — около 23 × 16 см, E3 — 14 × 14 см.

## Образцы (правила упаковки, настоящие ведомства)

- Диск кладут в бумажный карман или футляр, затем во внешний конверт; пломбу подписывают инициалами и датой, подпись
  заходит с ленты на бумагу; обычный скотч и скрепки пломбой не считаются:
  [Illinois State Police](https://www.crime-scene-investigator.net/PDF/evidence-packaging-procedures-illinois-state-police.pdf),
  [Indiana State Police, PEB-20](https://secure.in.gov/isp/labs/files/PEB-20_Evidence_Packaging_and_Submission_11-1-25.pdf),
  [LASD 5-04/010.60](https://pars.lasd.org/Viewer/Manuals/10008/Content/11887),
  [California DOJ](https://www.oag.ca.gov/sites/all/files/agweb/pdfs/cci/reference/evidence_collection.pdf).
- Печатный конверт вещдоков 6,5 × 9,5 дюйма с формой:
  [Idaho State Police](https://isp.idaho.gov/wp-content/uploads/Forensics/Evidence-Envelope-Labels-6.5-x-9.5-Proof_2.pdf).
- Настоящих фотографий таких конвертов 16.12 не открывал — только тексты правил; до модели выбранного вида — посмотреть фото.

## Наброски NB3

AI Studio, Nano Banana 3, аккаунт ULTRA, настройки по умолчанию, по одной попытке, один чат. Вложение: чистовой короб бюро при
белом свете (`.preview/evbox/bank/image1_box.jpg`) — только как стиль бюро (лента, ярлык). Кадры — вне git:
`E:/Projects/bunker-media/probes/3d/envelope7/gen/E1…E4.jpg` (2720 × 1530). На каждом — лицо слева, оборот справа.

- **E1 — как в игре:** простой крафтовый конверт, заклеен, одна строка маркером; больше ничего.
- **E2 — крафт + пломба бюро:** на обороте через клапан короткая красная лента бюро (как на коробах), росчерк с ленты на бумагу.
- **E3 — белый квадратный конверт для дисков** 14 × 14 см: наклейка бюро в углу (графы пустые), маркер, лента на клапане.
- **E4 — печатный конверт вещдоков бюро:** крафт, синяя печатная шапка со знаком, графы, таблица передач; маркер; лента.

Промпты (общая часть): «Image 1 is a render of a police evidence storage box from a detective game. It only shows the packaging
style of this county bureau of investigation in 2009. Do not show the box. Make a photorealistic studio photograph (neutral
mid-grey seamless background, soft even white light, soft contact shadows, camera three-quarter from above) of ONE sealed paper
envelope shown twice side by side: on the left its front face, on the right its back with the flap… Inside is one compact disc
in a paper sleeve: its round outline presses very faintly through the paper… On the front, written by hand with a thick black
permanent marker in one line of Cyrillic, exactly: "Прил. 7 · Сервер VL-31". Nothing else is written anywhere…» Различия — в
списке выше (E2: «one short strip of the solid red sealing tape from Image 1… a pen signature… runs off onto the paper»; E3:
«square heavy white paper disc mailer, about 14 x 14 cm, no window… one small cream paper label sticker…»; E4: «pre-printed
police evidence envelope… printed in one dark blue ink… five thin ruled lines… chain of custody table»).

## Итог прогона 16.12

- Надпись «Прил. 7 · Сервер VL-31» читается на всех четырёх.
- Контур диска генератор продавил слишком явно (на E3 — двумя кольцами): на модели — едва заметный рельеф.
- E3: строка вышла тонкой, как ручкой, а не маркером.
- E4: генератор сам вписал «Дело № 09-1128» и дату «28.10.2009», шапку «Вещественные доказательства» и подписи граф таблицы —
  это выдумка наброска, не канон; тексты граф были бы отдельной задачей.
- Оценка Claude: E1 — работает (минимум; ничто не говорит «бюро»). E2 — работает, рекомендация: тот же язык, что у коробов и
  пакета банка, пломба показывает «не вскрывали»; к файлу 52 добавится «клапан под лентой бюро». E3 — с оговоркой: сразу
  читается «диск», но третья белая вещь на столе и пустая наклейка. E4 — с оговоркой: ближе всего к настоящим, но новый текст
  и цифры на вещи.

## Второй заход 16.12: конверт в дизайне бюро (E5, E6)

Вопрос автора: «конверт откуда пришёл? сделаем в дизайне компании, откуда пришёл конверт?» Ответ по канону (01 §11 п. 16):
конверт сделало бюро — это выгрузка бюро с изъятой электроники объекта, приложение 7 к делу № 09-1128. Значит, дизайн
VAULTLINE не подходит (компания диск не передавала; фирменный конверт подсказал бы, что она что-то прислала, а запросов и писем
нет — A-272); дизайн бюро подходит и повторяет принцип пакета банка: вещь выглядит как место, откуда она вышла. E1 и E3 при
этом отпадают. Второй вопрос автора: какой конверт лучше, чтобы игроку было понятно, что он отличается и в нём диск.

Тот же порядок (NB3, ULTRA, один чат, по одной попытке, вложение — короб бюро). Кадры: `…/envelope7/gen/E5.jpg`, `E6.jpg`.

- **E5 — крафт 23 × 16 см** (как E2) + наклейка бюро на лице + красная лента на клапане.
- **E6 — квадратный конверт для диска из крафта, 14 × 14 см** + та же наклейка + та же лента. Рекомендация Claude.

Промпт E6 — общая часть выше, отличия: «square disc mailer made of heavy brown kraft paper, about 14 x 14 cm, no window… the
paper lies very slightly raised over it as a soft, barely visible round swelling - no sharp ring, no embossed circle… lower
right corner, one small cream paper label sticker (about 7 x 4.5 cm) in exactly the design of the label in Image 1… "Дело №
09-1128" and "Содержимое: Диск CD-R · 1 шт."; the last line holds only a short illegible pen signature… one short strip of the
solid red sealing tape from Image 1 runs across the edge of the flap». E5 — тем же чатом: «Only the envelope changes:
rectangular heavy brown kraft paper envelope, landscape, about 23 x 16 cm».

Что вышло:

- E6: квадрат читается как конверт для диска раньше надписи; на столе это единственный квадрат (листы вытянутые, короба бюро
  кремовые и большие, пакет банка белый). Надпись маркером и наклейка читаются, лента как на коробах.
- След диска на обоих мягче, чем в первом заходе, но круг всё ещё виден целиком; на модели — тише.
- E5: круг диска в вытянутом конверте выглядит случайным пятном, форма о диске не говорит.
- Строки наклейки «Дело № 09-1128», «Содержимое: Диск CD-R · 1 шт.», «Изъял» — предложение наброска, не канон и не принятый
  текст; на E6 генератор ошибся в шапке («РАССЛЕДОВАНІЙ»). Чистовая наклейка — вёрсткой, как на пакете банка.
- Если берём ленту: в файл игрока 52 добавится «клапан под лентой бюро»; если берём строку «Диск CD-R» на наклейке — это новый
  текст на вещи. И то и другое — по слову автора.
- Оценка Claude: E6 — работает (отличается формой, говорит «диск», остаётся в семье бюро, канон 52 не меняется). E5 — работает
  с оговоркой: бюро видно, диск — только из строки на наклейке.

## Модель E5 (16.12): выбор автора и что сделано

Автор: «давай E5. Убери только подпись под наклейкой „Опечатано“, там она не нужна, а подпись, которая на вещественных
доказательствах на стикере, сделай нормальную, а не закорючку. Там у нас есть принятая подпись детектива». Рекомендация Claude
(E6) не взята.

- **Вид:** крафт 229 × 154 мм, клапан 34,5 мм на обороте; на лице — надпись маркером и наклейка бюро Ф. ВД-1 (90 × 51 мм) в
  правом нижнем углу; на обороте — одна лента бюро 21 × 109 мм поперёк края клапана, без росчерка.
- **Подпись на наклейке** — принятая подпись Коннора `probes/doc_aging/signatures/connor_sig_C1-4.png` («Б. Коннор», выбор
  автора 11.12, SIG-C1 в `design/documents/nb3/HAND_PROMPTS.md`), ширина 30 мм.
- **Надпись маркером** — рукой Коннора: NB3 по образцу его руки `probes/doc_aging/hand/nb3_HW-C2.jpg`, кадр `gen/EH-1.jpg`
  (три строки, взята верхняя), длина на конверте 160 мм, штрих ≈ 1,6 мм.
- **Бумага** — фото NB3 без надписей: `gen/EF-1.jpg` (лицо), `EF-2.jpg` (оборот с клапаном), `EF-3.jpg` (раскрытый пустой:
  нутро клапана с клеевой полосой, сорванные волокна под клапаном). ULTRA, по одной попытке.
- **Наклейка и лента** — из исходников бюро, как на коробах: бумага `evidencebox/gen/EBF-6b.jpg`, знак бюро, Bahnschrift;
  лента — фото `EBF-5b.jpg`, надпись «ОПЕЧАТАНО · ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ» вёрсткой.
- **Файлы:** `envelope7.js` (модель), `envelope7_view.html` (просмотр при белом свете), `tools/make_maps.py` (карты →
  `probes/3d/envelope7/maps/envelope7.json`, 3,7 МБ). Рабочая копия — `probes/3d/desk_demo/dev52/`.
- **Вскрытие:** `setOpen(k)` — лента рвётся по краю клапана, клапан откидывается вверх (0…0,72), диск вынут и бумага опадает
  (0,72…1). Под клапаном — бумага со следом клея с кадра EF-3.

Промпты NB3:

- EF-1 (вложение — набросок E5): «Texture reference photo, strictly top-down orthographic view, 3:2 landscape. The same heavy
  brown kraft paper envelope as the left one in Image 1 (front face, about 229 x 162 mm, landscape), lying flat on a neutral
  mid-grey seamless background… completely BLANK: no writing, no marker, no label, no sticker, no tape… one compact disc in a
  paper sleeve inside… soft and barely visible round swelling, no sharp ring…».
- EF-2 (тем же чатом): «Now show the BACK side of this same envelope, as if it was flipped over left to right… closing flap
  along the whole top long edge: a straight-edged flap with slightly rounded lower corners, about 45 mm deep, glued shut flat…
  side seams and the bottom seam… Completely BLANK…».
- EF-3 (тем же чатом): «…OPENED and EMPTY: the flap has been peeled open and is folded all the way up, lying flat above the
  envelope body… band of old dried gum along its outer edge… matching band of torn paper fibres and dried gum residue… No disc
  inside…».
- EH-1 (новый чат, вложение — образец руки Коннора): «…The same man wrote one short line three times… thick black permanent
  marker with a bullet tip… exactly: "Прил. 7 · Сервер VL-31"… his handwriting from Image 1… no retracing, no underline…».

Проверено 16.12 (белый свет, кадры 1600 × 1000): лицо, оборот, наклейка крупно, вид под углом, скользящий вид, вскрытие 0,3 /
0,72 / 1 — ошибок страницы нет; шапка наклейки, «Дело № 09-1128», «Содержимое: Диск CD-R · 1 шт.», «Изъял: Б. Коннор»
читаются; на ленте росчерка нет.

Не сделано и расхождения:

- В комнату (`lite.html`), в прогрев и в артефакт конверт не подключён — ждёт приёма вида автором. Движение вскрытия по кадрам
  подряд не снималось (три положения).
- Круг диска на бумаге виден целиком (и след ступицы в центре) — так вышло у генератора, в цвете приглушено.
- Строка «Содержимое: Диск CD-R · 1 шт.» — новый текст на вещи, оставлен по наброску E5; автор его отдельно не подтверждал.
- По настоящим правилам опечатывания ленту клеят вдоль всего края клапана и подписывают инициалами с датой; короткая полоса
  поперёк клапана без подписи — упрощение, принятое автором с набросом E5.
- Следствия для игры (в общее задание VS Code, не сделано): конверт 229 × 154 мм вместо 162 × 114; клапан и лента на обороте
  — игрок переворачивает конверт; строки «Дело № 09-1128» на лице отдельной нет, она в наклейке.
- Файл игрока 52 («заклеен») про ленту бюро не говорит — правка только по слову автора.
- На ярлыках коробов и пакета банка в демо подпись Коннора — росчерк-заглушка; замена на принятую подпись — отдельным словом.
