# Конверт эпилога (L997) — вид до модели

Этап B комнаты следователя. Статус: **наброски показаны автору 16.12, вид не выбран.** Модели нет; в игре — болванка.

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
