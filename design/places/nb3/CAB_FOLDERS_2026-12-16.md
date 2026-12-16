# Шкаф Адама: тонкие папки вместо регистраторов (24-08, 24-09) — 16.12.2026

Автор 16.12: «давай D1 и нужно обновить вид папок на фото». Загадка D1: папка A-24 — тонкая картонная, с язычком; пять дел в шкафу должны быть такими же.
Настоящий образец держателя — чёрная проволочная наклонная подставка на 6 папок (metal incline desktop file sorter, 6 compartment; продаётся как офисный товар, выдача Bing Images 16.12).
Порядок язычков: лево, центр, право, [A-24: лево — пусто], центр, право. В коробке A-24 стоит задом наперёд, поэтому там её язычок справа.

## K1 — 24-09, красная рамка (Image 1 — вырезка 24-09 с рамкой, Image 2 — подставка, Image 3 — папка A-24 с кадра B2-3)

```
K1. Image 1 is a crop of a real flash photo of an office cabinet. Change only what is inside the red frame, then remove the red frame. Everything outside the frame stays exactly as it is: wood, shelves, the beige boxes on the right, the notebooks, light and grain.

Inside the red frame: take away all five black binders. In their place, standing on the same shelf, put one black wire incline desktop file sorter with SIX slots, the real office product shown in Image 2, facing the camera, so that the folders stand one behind another, each next one a little higher. It stands a little left of the middle of the free space and casts a soft flash shadow on the back wall of the cabinet.

In the sorter stand thin American manila file folders, the same kind of thin cardboard folder with a tab as in Image 3, landscape, a year old, tidy, each with only a few sheets inside. Five folders in six slots. Tabs are staggered, each tab has a small white sticker with a typed code, letter for letter, from front to back:
slot 1: A-11, tab left
slot 2: A-17, tab centre
slot 3: A-23, tab right
slot 4: EMPTY, no folder, only the bare black wire divider, a clearly visible gap as wide as one slot
slot 5: A-29, tab centre
slot 6: A-31, tab right
All five codes are fully visible. Folder width is about 30 cm, like real letter-size folders; they fit under the upper shelf.

Same camera, same on-camera flash, same warm dark exposure, same sharpness and noise as the rest of the photo. No other objects, no other text.
```

## Ход

| Проба | Что вышло |
|---|---|
| K1 | подставка, пять папок, коды верны ✅; пустое отделение не читается ❌; передняя папка слишком потрёпана |
| K2 (тот же чат: «пустое отделение должно быть видно сразу») | просвет с голой проволокой ✅; пропала A-17 ❌ |
| **K3** («верни A-17, у A-23 язычок справа») | A-11, A-17, A-23 — пусто — A-29, A-31 ✅ → вклейка в 24-09 |
| **K4** — 24-08, две рамки (полка и отражение), Image 2 — полка с K3 | все пять кодов и просвет ✅, коробки на месте ✅ → вклейка в 24-08 |
| **K5** — отражение в стекле на 24-09 | папки вместо регистраторов ✅; остались блики колец ❌ → убраны `design/places/fix_folders_2409.py`, отражение ослаблено до 0,6 |

Вклейка — `design/tools/nb_region_edit.py paste` (только зона рамок, остальное — исходник). 24-08: тон папок приглушён тем же скриптом (режим 08).
Файлы: `case_frames/PENDING/24/24-09_folders.png`, `24-08_folders.png` (4000 × 3000); генерации — `case_frames/nb3/K1…K5.jpg`.

## Сверка с каноном (в 100 %)

| Пункт | Источник | 24-09 | 24-08 |
|---|---|---|---|
| 5 папок: A-11, A-17, A-23, A-29, A-31 | опись 25 п. 2; 02 E01 | ✅ | ✅ |
| промежуток на одну папку между A-23 и A-29 | опись 25 п. 2; L905 | ✅ пустое отделение | ✅ |
| тонкие, по три листа (П-09) | L989 | ✅ | ✅ |
| средняя полка, шкаф открыт; тонер, тетради, степлер, коробка — прежние | 24-08, 24-09 | ✅ | ✅ |
| в отражении нет старых папок | — | ✅ | ✅ |

Статус раунда 1: **отклонён автором 16.12** — см. раунд 2. После «принимаю» — в FINAL, прежние — в `_old`, строки в `FINAL_FRAMES.md`.

## Раунд 2 (16.12): подставка стоит ровно

Автор о K3/K4: «очень сильно повернуты в сторону, не реалистично, не нравится; нужно чтобы они стояли более естественно, но было видно номера».
Решение: та же подставка, но **параллельно краю полки и коробкам**, лицом к дверцам. Лотки отброшены: язычки в них лежат плашмя, номер не прочесть.

| Проба | Что вышло |
|---|---|
| **L1** — 24-09: Image 1 — вырезка с рамкой, Image 2 — **схема кодом, вид спереди** (папки ступеньками, просвет) | стоит ровно, пять кодов, просвет с проволокой ✅; ложные буковки на листке A-11 ❌, папки как новые ❌ |
| **L2** — правка L1 | буковки убраны, тихий износ ✅ → 24-09 |
| **L4** — 24-08, Image 2 — полка с L2; в промпте: «нижний край папок идёт вверх вправо, как край полки» | параллельно полке, пять кодов ✅ → 24-08 |
| **L5** — отражение 24-09 | узкое, под углом дверцы ✅; ослаблено до 0,62 и размыто (`fix_folders_2409.py`) |

Замечание: с одной вкладки AI Studio Chrome отдаёт одно скачивание — следующий кадр делать в новой вкладке.
Файлы: `PENDING/24/24-09_folders.png`, `24-08_folders.png`. Сверка с каноном — те же пункты, все ✅. Статус: **на показе**; после «принимаю» — в FINAL, прежние — в `_old`, строки в `FINAL_FRAMES.md`.

## Раунд 3 (16.12): цвет и низкая подставка

Автор о раунде 2: «уже лучше», но цвет папок «слишком светлые и блеклые по сравнению с остальными вещами»; чёрные дуги в центре «зачем нужны? отвлекают».
Замер: папки L 79, коробки рядом L 45–48, цвет папок бледнее (b 22 против 31).

- `low_sorter_24.py` — средние дуги убраны, передняя опущена примерно до 40 % высоты; пустое место A-23…A-29 держится на разрыве ступенек и тени.
- `tone_folders_24.py` — цвет картона: **A1** песочный темнее, **A2** коричневый как коробки, **B1** приглушённый зелёный (B2 синий не показан: спорит с синей папкой на столе).
- После выбора: отражение 24-09 (там ещё высокая дуга и бежевый тон), края наклеек в 100 %, затем `PENDING/24`.

Статус: **на выборе автора**. В `PENDING/24` пока раунд 2.

## Принято (16.12): B1, приглушённый зелёный

Автор: «В1 хорошая идея, берем, цвета нашей компании». Доведено: наклейки по контуру, отражение с низкой подставкой и зелёными папками (`refl_folders_24.py`).
Порядок: `fix_folders_2409.py` → `low_sorter_24.py` → `refl_folders_24.py` → `tone_folders_24.py … B1`. Файлы — `FINAL/24/24-08.png`, `24-09.png`.

Сверка в 100 %: пять номеров A-11, A-17, A-23, A-29, A-31 ✅; просвет на одну между A-23 и A-29 ✅; листы внутри видны ✅; коробки, тетради, степлер, нижняя коробка не тронуты ✅; старых регистраторов в отражении нет ✅.

**Открытый вопрос:** зелёного нет ни у HEXON BIO (`#0A6E9C`, старый `#1F4E5F`), ни у VAULTLINE (горчичный `#C9A026`; в гамме бункера есть олива — ART-123). Показан C1, синий HEXON (`PENDING/24/24-0x_folders_C1blue.png`). Решает автор.
Тот же цвет — у папок загадки D1 (дело A-24 и пустые папки в коробке).
