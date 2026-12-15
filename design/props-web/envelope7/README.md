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
