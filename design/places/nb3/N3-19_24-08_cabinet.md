# N3-19 · 24-08 · шкаф по канону (открыт, 5 папок с промежутком)

Сверка принятого `FINAL/24/24-08.png` по правилу «список по канону» (08.12) — таблица в `design/places/FINAL_FRAMES.md`.
❌: дверцы шкафа закрыты (канон: «шкаф открыт» — кадр 9, опись 25 п. 1, 01, F66); папки на трёх полках, ~20 шт.
(канон: средняя полка — 5 папок с промежутком на одну между A-23 и A-29, нижняя — коробка бумаги, других нет);
⚠️ у ручек похоже на замочные скважины (канон: «замка нет»). Остальное ✅. Промпт — в чат с N3-9c или новый чат с
`FINAL/24/24-08.png`.

```
N3-19. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, the rug, the bag on the floor, colours, texture and grain — and change only the tall glass-fronted wooden cabinet on the left wall:
- Both glass doors stand open, swung toward the room. Plain knobs, no keyholes, no lock.
- Inside, the top shelf is empty.
- The middle shelf holds exactly five ring binders standing upright in a row, with a clear gap the width of one binder between the third and the fourth. Each spine has a small white label, too small to read from here.
- The bottom glass shelf holds one closed cardboard box of printer paper and nothing else.
- No other binders, files or objects anywhere in the cabinet. The closed lower cupboard stays as it is.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

## Результат (09.12, генерации — Claude через Claude in Chrome в AI Studio)

- **N3-19** (`nb3/N3-19_24-08.jpg`): дверцы открыты ✅, верх пуст ✅, коробка ✅, стол и сумка как были ✅; средняя
  полка — 8 папок, промежуток заполнен серой вставкой ❌.
- **N3-19b** (тот же чат, «оставь ровно пять»): без изменений — 8 папок ❌. Счёт мелких одинаковых вещей Nano Banana
  не держит.
- **N3-19c** — полка собрана кодом (3 + промежуток + 2), но пустая часть видна как вставленная панель ❌.
- **N3-19d** (новый чат, «сделай пустую часть естественной, папок не добавляй»): фон стал естественным, но промежуток
  закрыт — 6 папок подряд ❌.
- **N3-19e** = N3-19d, где 4-я папка заменена кодом на пустую часть той же полки (стенка + дно, тени от боковин):
  **3 папки, промежуток, 2 папки** ✅. Апскейл SeedVR2 7B до 4000 × 3000 (Sony W210, 4:3) →
  `PENDING/24/24-08_4K.png`, ждёт «кладём».

Урок: точное число одинаковых предметов — не просить у генератора, а доводить кодом по его же картинке (убрать
лишнее, взять фон из пустой части той же полки).

## Читаемость «одной не хватает» (автор 09.12): болванки 1–3, без апскейла

Канон: «дела этапа A по кодам» A-11, A-17, A-23, A-29, A-31, промежуток между A-23 и A-29 (опись 25 п. 2, 02 F66).
Коды на наклейках корешков — наложение кодом (`.preview/nb3/SH-*.jpg`).
1. Как сейчас + коды. Справа пусто — промежуток теряется. Канон не меняется.
2. Широкие папки во всю полку, A-29 привалилась в промежуток. Ряд плотный, видно, что одну вынули; коды крупнее.
   Канон не меняется (ширина папок не задана; наклон — деталь кадра 9).
3. Справа три коробки тонера, на верхней полке тетради в плёнке и степлер; промежуток вернул кодом (NB его закрыл).
   **Меняет опись 25** (новые строки) — решение автора, на сборке канона.
Цвет: одна серия, одного цвета (чёрные); синие — не делать: синяя папка Адама на столе станет «шестой».

**Выбор автора 09.12: вариант 3.** Чистовая: SH-C + промежуток из N3-19e (затемнён как ниша) + наклейки очищены от
псевдотекста (2K) → SeedVR2 4000 × 3000 → коды и линия под ними кодом (`design/places/spine_codes.py`, наклейки
дочищаются и в 4K) → `PENDING/24/24-08_4K_SHC_codes.png`. Опись 25 дописать на сборке канона.
