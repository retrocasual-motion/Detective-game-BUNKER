# Конверт эпилога (L997) — вид до модели

Этап B комнаты следователя. Статус: **K1–K3 отклонены автором 16.12 («конверты повторяются и сливаются»); показаны P1–P3 и способы услышать Мику S1–S4, выбор не сделан.** Модели нет; в игре — болванка.

## Что в каноне

- A-270, A-271, 03 §8: после заключения и ответа бюро на столе появляется конверт (подсвечен, пока не открыт). Внутри —
  страница The Signal со статьёй С. Грей (F118); рядом — её голосовое специалисту (благодарит за правду, «статья вышла»).
  Тексты статьи и голосового — по слову автора (A6-D), здесь их нет.
- **Кто прислал конверт, в сводах не сказано.** В игре временная строка «конверт от бюро».
- The Signal — сайт независимого редактора (марка TS-1: точка и две дуги, фиолетовый `#6A3D9A`), не печатная газета;
  в 03 при этом стоит «газетная страница». Вопрос автору: что лежит внутри — газетная полоса или распечатка страницы сайта.
- Игра (только чтение): `game/packages/game-web/src/room/decor.ts` — конверт C5 229 × 162 мм посередине стола, ближе к
  игроку; `EPILOGUE` в `game/packages/api/src/app.ts`.

## Варианты (кто отправитель — тот и вид)

| Метка | Что это | Оценка |
|---|---|---|
| K1 | Как было: конверт бюро из крафта с наклейкой, как «Прил. 7» | с оговоркой: выглядит ещё одним приложением дела, от «Прил. 7» отличается одной наклейкой |
| K2 | Письмо от С. Грей по почте: крафт 6 × 9 дюймов, адрес от руки, штамп The Signal, марки с гашением | работает: с первого взгляда «не из дела, пришло снаружи»; почерк Мики узнаёт тот, кто видел её блокнот |
| K3 | Межведомственный конверт бюро со шнурком: таблица «кому — от кого», прежние строки зачёркнуты, в отверстия видна бумага | работает: вещь со следами обращения, открывается шнурком; но отправитель — Коннор, а не Грей |

Наброски (NB3 через AI Studio, аккаунт ULTRA, 2K, поверх кадра игры «вещь в руках»):
`E:/Projects/bunker-media/probes/3d/epienv/nb3/` — `K2-3.jpg`, `K3-1.jpg` (K2-1 и K2-2 — брак: генератор перенёс круглый
след диска с исходного кадра, во втором ещё и номер дела с ошибкой). Надписи на набросках — черновые: адрес, строки
таблицы и имя отправителя в канон не внесены; почерк Мики — по её образцу, не шрифтом.

Настоящие образцы: межведомственные конверты со шнурком и таблицей маршрута —
[Uline S-10018](https://www.uline.com/Product/Detail/S-10018/Paper-Office-Envelopes/String-and-Button-Inter-Department-Envelopes-10-x-13),
[Universal UNV63568](https://www.webstaurantstore.com/universal-unv63568-97-10-x-13-kraft-string-and-button-interoffice-envelope-box/328UNV63568.html)
(крафт 28 фунтов, 10 × 13 дюймов, колонки «дата — кому — отдел — от кого»).

## Промпты

**K2-3** (Image 1 — кадр с высоким конвертом, без следа диска):

```
K2-3. Image 1 is a frame from a 3D game: a tall kraft inter-office envelope is held up in front of a dim detective's office desk. Keep the room, the desk, the lighting, the camera and everything else exactly as it is. Replace ONLY the tall envelope in the centre with a completely different envelope, centred at the same place, same soft warm light from the upper left, looking like a photograph of a real object. The new envelope: a used US 6 x 9 inch brown kraft catalog envelope seen from its address side, LANDSCAPE (wider than tall, about 31 percent of the frame width and 37 percent of the frame height), sent by ordinary mail in autumn 2009 by an independent journalist. It has NO string, NO buttons, NO printed table, NO holes. Details: (1) hand-addressed in blue ballpoint in a natural quick confident hand with uneven pressure, in Russian, two lines right of centre: «Окружное бюро расследований» and below it «специалисту по делу № 09-1128» (digits zero nine, dash, one one two eight); (2) top-left corner: a small return-address rubber stamp in purple ink (#6A3D9A): a simple mark, a dot with two concentric arcs of equal thickness to its right like a radio signal, and the words THE SIGNAL in bold serif capitals, no frame around it; ink slightly uneven, tilted 2 degrees; (3) top-right corner: two ordinary US postage stamps with a plain flag design and a black wavy-line postmark across them, no readable city; (4) paper: real kraft with visible fibres, slightly soft corners, one light diagonal crease from the mail, perfectly flat otherwise with only a faint straight-edged rectangular impression of a few folded sheets inside; absolutely no circular or ring-shaped marks; no stains, no tears. No other text, no logos, no barcodes, no stickers, no hands. Photorealistic.
```

**K3-1** (Image 1 — кадр игры с конвертом «Прил. 7» в руках):

```
K3-1. Image 1 is a frame from a 3D game: a kraft envelope is held up in front of a dim detective's office desk. Keep the room, the desk, the lighting, the camera and everything else exactly as it is. Replace ONLY the envelope in the centre with a different envelope: same position, centred, same soft warm light from the upper left, looking like a photograph of a real object. The new envelope: a well-used US government inter-department delivery envelope, brown kraft, portrait format 9 x 12 inch, so it is taller than the old one (about 60 percent of the frame height) and narrower. Seen from its printed side. Details: (1) at the top, the flap closed with a red string wound in a figure eight around two round red paper buttons (string-and-button closure); (2) printed in black at the top, under the flap, one line in Russian: «МЕЖДУ ОТДЕЛАМИ · ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ»; (3) below it a printed routing table with thin black lines, three columns headed «Дата», «Кому», «От кого» and about fourteen empty rows; the first four rows are filled by hand with different pens (blue, black) with single short words «Архив», «Канцелярия», «Экспертиза», «Архив» and each of these four rows is crossed out with one straight pen line; the fifth row, not crossed out, reads in blue ballpoint «Специалисту, дело 09-1128» and in the last column «Б. Коннор»; the remaining rows are empty; (4) a row of five round punched holes (about 15 mm) across the lower part of the envelope, through which white paper is visible inside; (5) paper: real kraft with fibres, soft worn corners and edges from many trips, light handling creases; no stains, no tears. No other text, no logos, no barcodes, no stickers, no hands. Photorealistic.
```

## Второй заход (16.12): посылка снаружи и голос Мики

Слова автора: K1–K3 не нравятся — «конверты повторяются и начинают сливаться», «как будто у нас один вид конверта в
нашем мире»; конверты дела приходят одним способом, другие — по-другому; эпилог — «сразу понятно, что новый конверт
из внешнего источника»; логотип, марки, The Signal — нравятся; сразу продумать, как включается голос Мики, вместе со
статьёй.

### У каждого источника своя упаковка

| Источник | Упаковка | Чем открывается |
|---|---|---|
| Бюро, вещи дела | крафт с наклейкой бюро («Прил. 7»), короба | клапан с лентой и печатью |
| Банк | запечатанный пакет банка, плёнка | лента пакета |
| Личное (Кейт) | её конверт, свой вид — ещё не сделан | — |
| Почта снаружи (The Signal) | **не крафт**: P1–P3 ниже | своё движение, не клапан |

### Наброски P1–P3 (NB3, ULTRA, поверх того же кадра игры; файлы — в `…/epienv/nb3/`)

| Метка | Что это | Действие игрока | Оценка |
|---|---|---|---|
| P1 | белый жёсткий картонный пакет «Не сгибать» с отрывной лентой; круглая фиолетовая наклейка The Signal, адрес на наклейке, три марки | щелчок по язычку — лента рвётся вдоль края | работает: новое движение и новый материал; листы внутри не сложены |
| P2 | фиолетовый конверт в цвет издания, белая круглая наклейка с маркой, адрес от руки на наклейке, марки | клапан, как у «Прил. 7» | с оговоркой: самый заметный на столе, но открывается так же, как конверт бюро |
| P3 | белый пухлый пакет с пузырьками, квадратный бугор от диска, штамп The Signal, адрес маркером, «Хрупкое» | оторвать скотч сбоку | работает, только если голос приходит вещью (S3) |

Образцы: жёсткие пакеты «stay flat» с отрывной лентой —
[JAM Paper 9 × 11,5](https://staples.com/jam-paper-stay-flat-photo-mailer-stiff-envelopes-with-self-adhesive-closure-9-x-11-5-white-6-rigid-mailers-pack-2pswb/product_2102902),
[Office Depot, белый картон 9 × 12](https://www.walmart.com/ip/Office-Depot-White-Chipboard-Photo-And-Document-Mailer-100-Recycled-9in-x-12in-Pack-Of-24-30742-OD/596969743);
запас — белый Tyvek с зелёной каймой «First Class»
([Staples ST19856](https://staples.com/staples-first-class-self-seal-catalog-envelope-9-x-12-white-with-green-diamond-border-100-box-st19856/product_534958))
и бандероль-лента на сложенной газете ([Wrapper](https://en.wikipedia.org/wiki/Newspaper_wrapper)) — только если у The Signal
появится бумажный выпуск.

Замечания к наброскам: в P1 номер дела набран «09-II28» (машинописные единицы) — в чистовом «09-1128»; надписи
«Не сгибать», «Хрупкое» и адрес — черновые.

### Как игрок слышит Мику

Что есть в игре: у телефона стола — входящий звонок с красной лампой (`deskphone/call.ts`), трубка, набор, повтор; у
компьютера — дисковод и плеер. Голос Мики по канону живёт на ручке-диктофоне («пересказов в блокноте нет — они на
диктофоне»); сама ручка — вещдок на столе игрока.

| Метка | Как | Оценка |
|---|---|---|
| S1 | сообщение на телефоне стола: лампа мигает медленно, снял трубку — вместо гудка её голос; положил и снял — повтор | работает: вещь уже на столе, новых кнопок нет; так показывают ждущее сообщение конторские аппараты |
| S2 | живой звонок: телефон звонит, снял трубку — она говорит | с оговоркой: специалист молчит в ответ; пропустил — не переслушать |
| S3 | запись вещью в посылке: малый диск 8 см в бумажном кармашке → лоток дисковода → плеер | с оговоркой: повторяет ход «Прил. 7»; по характеру точно — она всё наговаривает на диктофон |
| S4 | письмо на почту следствия со звуком во вложении | не работает для финала: уводит концовку в монитор, посылка лишняя |

Статья: C1 — газетная полоса (как записано в 03; тогда нужен бумажный выпуск), C2 — распечатка страницы сайта
(сходится с L296: The Signal — сайт). Тексты статьи и голосового — по слову автора (A6-D).

### Промпты P1–P3

Общее начало: «Image 1 is a frame from a 3D game: a tall kraft inter-office envelope is held up in front of a dim
detective's office desk. Keep the room, the desk, the lighting, the camera and everything else exactly as it is. Replace
ONLY the tall envelope in the centre with a completely different mail piece, centred at the same place, same soft warm
light from the upper left, looking like a photograph of a real object.» Конец: «No other text, no logos, no barcodes, no
hands. Photorealistic.»

- **P1:** a used WHITE rigid chipboard stay-flat photo and document mailer, 9 x 11.5 inch, LANDSCAPE (36 % of frame
  width, 46 % of height) … NOT kraft brown … visible 1.5 mm grey board edges; (1) perforated cardboard tear strip along
  the whole top edge, pull tab at the right end, row of tiny red arrows; (2) red bold condensed capitals «НЕ СГИБАТЬ»
  with thin red rules, lower left; (3) round purple (#6A3D9A) paper sticker ~45 mm with white dot-and-two-arcs mark,
  under it purple bold serif THE SIGNAL; (4) white self-adhesive address label, slightly crooked, typewritten, two
  lines; (5) three US flag stamps, wavy-line postmark, no readable city; (6) scuffed corners, grey rub marks, one dent.
- **P2:** a used 9 x 12 inch catalog envelope of matte deep plum-purple paper (#5E3A8C), LANDSCAPE, address side;
  (1) round WHITE sticker ~45 mm with purple mark and THE SIGNAL; (2) white address label hand-written in blue
  ballpoint, two lines; (3) three stamps and postmark; (4) edges and corners rubbed lighter, one crease, faint
  straight-edged impression of flat sheets, no circular marks.
- **P3:** a used small padded bubble mailer, 7 x 10 inch, LANDSCAPE (32 % × 40 %), smooth WHITE paper outside, puffy,
  crimped side seams, bubble grid showing faintly; raised SQUARE bulge ~9 cm from a thin disc sleeve inside;
  (1) purple rubber stamp, tilted 3°: mark + THE SIGNAL; (2) address written directly with black felt-tip marker;
  (3) four stamps and postmark; (4) small red-and-white sticker «ХРУПКОЕ»; (5) flap on the right short side sealed
  with clear tape; (6) grey scuffs, crushed corners.
