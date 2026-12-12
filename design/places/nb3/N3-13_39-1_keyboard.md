# N3-13 — медкабинет 39-1: щит ключей не на двери

Автор 08.12: контраст — «как было» (без правки кодом). Вопрос: щит ключей висит на двери — правильно ли?

**Нет, неправильно.** Канон/опись: INVENTORY §4.5 — «щит ключей на стене у двери». В 3D (`bunker_blockout.py`
«щит ключей», камера 39-1) щит — на правой (северной) стене ближе к двери, за стеклянным шкафом; двери в кадре 39-1
нет — камера стоит в дверном проёме. Генератор ещё в пилоте нарисовал справа створку с ручкой и замком и повесил щит
на неё. Это и выглядит «на двери». Плюс по LV-15 щит (1,3–1,75 м в 3D) пересекал бы полосы — опускаем на бирюзу.

- **K-A** — створку убрать: справа ближняя часть правой стены, бирюза до 1,5 м с полосами, щит на ней под полосами.
  Совпадает с 3D и описью; щит в общем виде остаётся (как в CAMERA_POINTS 39-1).
- **K-B** — створку оставить (дверь открыта внутрь), щит с неё снять; в 39-1 щита нет, он только на своём кадре 39-5.

После выбора — 3D: щит ниже полос (≈ 1,0–1,45 м).

```
N3-13a. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and fix only the right foreground. The light grey panel on the right with the door handle and lock plate is not a door: remove the handle, the lock plate and the door edge. This surface is the near part of the room's right wall, painted exactly like the other walls — deep petrol teal up to about 1.5 m with the three thin light stripes along its top, light grey above — with the same concrete texture, its stripes running on in perspective from the stripes on the right wall behind the glass cabinet. The wooden key board with its red key tags stays on this wall, same size and look, lowered a little so it hangs on the teal paint just below the stripes.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

```
N3-13b. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only one thing: the light grey panel on the right is the room's open door; keep it with its handle and lock plate, but remove the wooden key board and all its keys from it completely, so it is a plain painted door with the same paint texture.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**N3-13a не годится** (`case_frames/nb3/N3-13a_39-1.png`): створку заменил стеной лицом к камере — справа выходит
случайный угол, такой стены в комнате нет. Автор: дверь справа оставить, щит перенести на левую стену у входа.
Оценка: работает — «на стене у двери» (опись) сохраняется, щит в общем виде виден. Цена: в 3D щит и камера 39-5
переезжают на левую стену у двери (после результата).

```
N3-14. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only the key board:
- The light grey panel on the right is the room's open door; keep it with its handle and lock plate, and remove the wooden key board and all its keys from it, so it is a plain painted door with the same paint texture.
- Hang that same wooden key board on the left wall close to the camera, near the doorway, fully in frame: on the teal paint just below the stripes, at about 1.2–1.45 m, seen at a steep angle along the wall in correct perspective. Six small hooks in two rows of three, red plastic key tags on five of them, the third hook of the top row empty; above each hook a blank strip of white medical tape as a label, with nothing written on it.
- The left wall around the board keeps its paint, stripes and texture; the board casts a slight soft shadow on the wall.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**N3-14** (`case_frames/nb3/N3-14_39-1.png`): щит на левой стене, по описи верно (6 крючков, третий пуст, ярлыки
пустые), дверь чистая. Минусы: низко (≈ 1,0–1,3 м), далеко; и щит повёрнут почти анфас, а не лежит на стене в
перспективе. Автор: ближе к камере и выше, на уровне человека.

```
N3-15. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and move only the wooden key board on the left wall:
- Move it closer to the camera along the left wall, near the left edge of the frame but fully in frame, and higher, at a comfortable height for a standing adult to take a key: its centre about 1.55 m above the floor. It hangs over the stripes; the stripes run on behind it and continue on both sides.
- It lies flat against the left wall and is foreshortened exactly like the wall: its top and bottom edges converge toward the far end of the room in the same perspective as the stripes, the near side taller than the far side. Being closer, it looks larger than now.
- Keep the board itself exactly the same: six hooks in two rows of three, red plastic key tags on five of them, the third hook of the top row empty, blank strips of white medical tape above the hooks with nothing written on them; a slight soft shadow on the wall.
- Where it hung before, the teal wall continues plain with the same texture.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**N3-15** (`case_frames/nb3/N3-15_39-1.png`): щит выше (центр ≈ 1,55 м, поверх полос) и ближе — автор доволен
положением, сомневается в стиле. Оценка: да, выделяется — тёплая рыжая доска самое яркое и насыщенное пятно в левой
половине кадра. А щит — улика (крючок 3 пуст), P-1: улика не должна быть подсвечена и красивее фона. Материал в описи
не задан (только 6 крючков, полоски пластыря, красные бирки). Перспектива щита всё ещё почти анфас — мелочь.

- **KS-A** — фанера, крашенная светло-серой эмалью, как шкаф и дверь: сливается с комнатой, бирки читаются.
- **KS-B** — дерево оставить, но тёмное, тусклое, с потёртым лаком: меньше рыжего.

```
N3-16a. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only the material of the key board on the left wall: same size, position, hooks, red key tags, the empty third hook and the blank white tape labels, but the board itself is a plain plywood panel painted in light grey enamel, the same paint as the glass cabinet's frame and the door, slightly worn at the edges, screwed flat to the wall. It should read as part of the room, not stand out.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

```
N3-16b. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only the look of the key board on the left wall: same size, position, hooks, red key tags, the empty third hook and the blank white tape labels, but the wood is darker and dull — old dark-stained plywood with worn, matt varnish, no orange glow — so it sits quietly on the wall and does not stand out.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**KS-C (автор): фанера, бирюзовая эмаль.** Оговорка: щит висит поверх полос — нижняя половина на бирюзе (почти
сольётся), верхняя на светлом. Поэтому эмаль на тон темнее стены и чуть глянцевее — контур виден, но тихо.

```
N3-16c. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only the material of the key board on the left wall: same size, position, hooks, red key tags, the empty third hook and the blank white tape labels, but the board itself is a plain plywood panel painted in teal enamel, one shade darker than the teal wall paint and slightly glossier, with a little wear at the edges showing the plywood, screwed flat to the wall. Its outline stays visible against both the teal and the light grey wall, but it reads as part of the room and does not stand out.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**Ключи на щите (автор 08.12: «почему бирки без ключей?»).** Должны быть ключи. Канон: аварийный дубликат ключа
кабинета хранится у медика (E38, A-98/A-108), на фото Дэна у Адама на поясе ключ с яркой биркой медкабинета (F122,
A-217); опись 39 — 6 крючков, красные бирки, крючок 3 пуст. Пустой крючок значит «ключа с биркой нет» — а у остальных
пяти ключ с биркой должен висеть, иначе связь «пустой крючок ↔ красная бирка у Адама» теряется и щит выглядит бутафорией.
Генератор с пилота рисует одни бирки. Правка — на выбранном N3-16a (серая эмаль).

```
N3-17. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only what hangs on the key board on the left wall: on each of the five hooks that now hold a red plastic tag, the tag hangs on a small steel split ring together with one ordinary metal door key — a plain cylinder-lock key, brass or nickel, with no visible numbers or writing. The third hook of the top row stays completely empty: no key, no tag, no ring. The board, its blank white tape labels and its position stay exactly the same.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**Сверка с файлом игрока 39 (08.12, правило «список по канону»).** Фото 5: «Деревянная доска с шестью крючками, над
каждым — подпись от руки на полоске пластыря… На крючках 1, 2, 4, 5, 6 — ключи с одинаковыми ярко-красными бирками.
Крючок 3 пуст». Моя ошибка выше: «материал в описи не задан» — задан, дерево; и полоски не пустые, а подписаны от руки.
Значит серая эмаль (N3-16a) расходится с текстом; по канону — дерево, а против P-1 — тёмное и тусклое (KS-B).

```
N3-18a. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only the wooden key board on the left wall, keeping its size and position:
- The wood is darker and dull — old dark-stained plywood with worn, matt varnish, no orange glow — so it sits quietly on the wall.
- On each of the five hooks that now hold a red plastic tag, the tag hangs on a small steel split ring together with one ordinary metal door key — a plain cylinder-lock key, brass or nickel, no visible numbers.
- The third hook of the top row stays completely empty: no key, no tag, no ring.
- Each strip of white medical tape above a hook carries a short handwritten note in blue ballpoint, too small to read from here — just a few scribbled marks.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

```
N3-18b. (только если автор оставит серый щит и решит править текст фото 5) Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only what is on the key board on the left wall: each strip of white medical tape above a hook carries a short handwritten note in blue ballpoint, too small to read from here — just a few scribbled marks; and if a red tag hangs without a key, add one ordinary metal door key on the same steel ring. The third hook of the top row stays completely empty. The board itself stays exactly as it is.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**N3-17** (`nb3/N3-17_39-1.png`, серый щит): ✅ ключ на кольце с каждой из пяти бирок, ✅ крючок 3 пуст. Полоски пустые —
так и надо: подписи от руки накладываем сами после генерации (автор: «текст ты сам хотел вписать, чтобы не поплыл»;
design/CLAUDE.md). N3-18a/b выше отменены. Остаётся материал: дерево по тексту фото 5 или серый с правкой текста.

```
N3-18. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the lights, the wall paint and stripes, the vault, pipes, floor, colours, texture and grain — and change only the material of the key board on the left wall: the same size and position, the same hooks, keys, red tags and the empty third hook, the same blank strips of white tape, but the board is now old dark-stained plywood with worn, matt varnish and no orange glow, so it sits quietly on the wall.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**Пол (автор 08.12 по N3-17):** «совсем грязный опять… некрасивый» — полосы, разводы, потёртости по всему линолеуму.
Нужен опрятный, но не гладкий (как со стенами: убрать грязь, оставить материал).

```
N3-20. Keep everything in this photo exactly as it is — camera, framing, furniture, every object, the key board with its keys, the lights, the wall paint and stripes, the vault, pipes, colours and grain — and change only the floor: the same grey linoleum, but clean and well kept, freshly mopped. Remove the streaks, smears, scuff marks and blotches. Keep the material visible: a fine, even linoleum speckle, a gentle matt sheen with soft reflections of the lamps, slight unevenness of the sheets, a seam or two, and only a little light wear in the walkway from the door to the desk.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**N3-20 — пол не изменился** (автор). Причина: «тот же линолеум, но чистый» NB3 читает как «оставить». Крупно видно, что
полосы — это сам рисунок (мраморный линолеум с прожилками) плюс царапины; кодом их не убрать — рисунок размажется.
Правка формулировкой «замени покрытие»: замену материала NB3 делает (стена, щит).

```
N3-20b. Keep everything in this photo exactly as it is — camera, framing, furniture and their legs, every object, the key board with its keys, the lights, the wall paint and stripes, the vault, pipes, colours and grain — and replace the floor covering: instead of the streaky, scratched marbled linoleum, the floor is newer plain light-grey vinyl sheet flooring with a fine, even speckle and no streaks, no veins, no scratches, no smears. Clean and well kept, with a soft matt sheen and gentle reflections of the lamps, a straight welded seam or two, a slight unevenness of the sheets and the same dark skirting along the walls. Same light and shadows on the floor as now.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**N3-20b — пол снова без изменений**, и модель дописала текст на бирки ключей (текст накладываем сами). Похоже, длинная
история чата держит картинку: в одном чате уже 6 правок. Дальше — **новый чат** только с N3-17, правка пола первой
строкой, «оставить» — коротко после. Если и это не возьмёт — пол делаем сами (маска пола, новое покрытие, свет и тени
переносим с исходного).

```
N3-20c. Replace the floor covering in this photo. The current floor is streaky marbled linoleum full of veins and scratches — remove it completely. The new floor is plain light-grey vinyl sheet with a fine, even, small speckle, clean and well kept, with no veins, no streaks, no scratches and no smears; a soft matt sheen with gentle reflections of the lamps, a straight seam or two, the dark skirting along the walls as now, and the same light and furniture shadows on it as now.
Everything else stays exactly as it is: camera, framing, furniture and their legs, every object, the lights, walls, stripes, vault and pipes. The key board stays as it is, and the red key tags stay blank — no writing on them.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**N3-20c (новый чат) — пол сменился, автор: «в целом норм» (09.12).** Вывод: при залипании в длинном чате — новый чат
с последним кадром, правка первой строкой. Крупно: 5 ключей ✅, крючок 3 пуст ✅, бирки без текста ✅, ножки и тени ✅.
Подписи на пластыре — `design/places/tape_labels.py` (Ink Free, синяя ручка, тексты фото 5). Итог —
`FINAL/39/39-1.png`. К сборке канона: щит — крашеная фанера (текст фото 5), настольная лампа — в опись 39.
