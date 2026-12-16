# Пакет, ярлыки и короб личных вещей в 3D: снимки, промпты, сборка

Статус: **вид пакета в 3D автор отклонил 16.12.2026** («страшно, смятый», прежний PB-12 «гораздо симпатичнее»): по всей плёнке
мелкая рябь с острыми бликами. Порядок теперь: сначала вид картинкой и «да» автора, потом сборка. На выбор — A1, A2, B1, B2 (ниже); короб
отдельно не обсуждался. Все снимки — NB3, 2K, 0 кредитов. Пути — в `bunker-media/probes/`.
Принятый вид — `belongings/45/PB-12.jpg`. Настоящие пакеты и бирки на верёвочке смотрели в поиске картинок 16.12 (прозрачная плёнка,
цветная застёжка, картонная бирка на шнурке): вид совпадает.

## Сборка

| Что | Чем |
|---|---|
| плёнка, рельеф складок, восемь ярлыков, шнурок | `design/props-web/belongings/tools/tex_bag.py <probes> <tex 3D>` |
| карты короба и лица вещей остальных семи | `tools/tex_box.py <probes> <принятые виды> <tex 3D>` |
| модель пакета, шнурка, заготовки вещей | `things3d.js`: `bag`, `stuff` |
| короб | `props-web/evidencebox/evbox.js` из ветки `claude/desk-handoff` (ещё не в main), масштаб 857, крышка снята |
| страница | `belongings.html`, `tools/build.py`; проверка — `tools/frames.py` |

- **Пакет 220 × 300 мм, один на всех.** Плёнка ложится на вещи расчётом: карта глубины содержимого с двух сторон, поверх неё мембрана.
  Меняются только вещи и ярлык.
- **Один предмет на весь путь.** Из короба пакет выходит вверх вдоль себя, ярлык соскальзывает с края. Высыпание (`pour`) — функция времени:
  застёжка расходится, пакет опрокинут, вещи съезжают к горловине и падают по одной, пустой пакет уходит за кадр. Назад — тот же путь обратно.
- В коробе браслет часов прижат к корпусу (морф), в лотке расправлен.
- В коробе ярлыки лежат внахлёст слева направо: строка с именем видна у каждого.
- Вещи остальных семи — **заготовки** (принятый вид на лице и толщина); из пакета пока не высыпаются.

## Проверено / не проверено

- Вся цепочка туда и обратно по кадрам; касания 852 × 393; ход в реальном времени 16,7 мс, худший кадр 25 мс (RTX 5090).
- Не проверено: слабый ноутбук, настоящий телефон, вместе с комнатой игры. Короб со всеми пакетами — 395 тыс. треугольников с тенями
  (рисуется только при движении); для ноутбука может понадобиться упростить часы и отвёртку внутри короба.
- Расхождение: у короба W3 крышка изнутри крафтовая, а принятый лоток внутри белый. Решает автор.
- «Ключ — из кармана куртки» (Коул), «Конверт — из медсумки» (Уолш) — **предложено**, слова Коннора ждут «да» автора.

## Промпты

### BG-1. Пустой пакет на чёрном бархате

Образец: `belongings/45/PB-12.jpg (вырез пакета)`. Результат: `belongings/bag/SV_BG-1.jpg`.

```
BG-1. Image 1 shows a clear plastic zip bag with things in it. Photograph THE SAME kind of bag EMPTY: thin clear polyethylene, red line on the zip strip, two parallel zip ridges, side heat seals, bottom fold. Portrait format, the bag is 220 mm wide and 300 mm tall.

The bag lies flat on pure black matte velvet, shot strictly from above, orthographic, no perspective, the whole bag in the frame with a small even black margin, all four edges straight and parallel to the frame, corners square.

Because the film is clear and the background is pure black, the bag is visible ONLY by its highlights: soft natural wrinkles and creases pressed by things that were carried inside, a few larger gentle folds across the middle, small sharp glints at the corners and along the side seals, broad soft window reflection in the upper part. Film between the highlights is fully transparent, so it stays black. The red zip line is continuous from edge to edge. Wrinkles are irregular and calm, not crumpled foil, not a repeated pattern.

Nothing inside, no tag, no string, no label, no text, no hole. Neutral white light, no colour cast except the red line.
```

### BT-1. Ярлык с двух сторон и шнурок

Образец: `belongings/45/PB-12.jpg (вырез ярлыка)`. Результат: `belongings/bag/SV_BT-1.jpg`.

```
BT-1. Image 1 shows a small manila cardboard shipping tag on a cotton string, tied to a bag. Make a parts photo sheet of THE SAME tag and string, plain light grey background, soft even neutral white light, strictly from above, orthographic, no perspective, wide empty gaps.

1. LEFT: the tag FRONT, lying horizontally: 110 mm wide, 55 mm tall, two cut corners on the LEFT short side, round hole 5 mm with a brown reinforced paper ring near that side. Completely BLANK: no writing, no print. Thick warm manila card, fine paper fibres, slightly softened corners, one faint bend across one corner, light rubbing on the edges. Clean, not old, not yellowed, no stains.
2. RIGHT: the tag BACK, the same size, mirrored: cut corners and the ring on the RIGHT short side, blank, with a light pressure dent and a few faint rub marks.
3. UNDER them: one straight horizontal piece of the same twisted natural cotton string, 2 mm thick, as long as the picture width allows, every twist of the fibres sharp.

No text, no numbers, no logo. Very soft contact shadow only.
```

### HW-C7. Строки ярлыков: Моро, Сато, Харт, Пирс, Силва

Образец: `doc_aging/hand/nb3_HW-C2.jpg (рука Коннора)`. Результат: `doc_aging/hand/nb3_HW-C7.jpg`.

```
HW-C7. Image 1 shows real handwriting of one man, a county police investigator in his forties: black ballpoint pen, quick practical Russian cursive, slightly slanted to the right, small and firm. Write new lines by THE SAME HAND with the same pen on a plain white sheet, flat scan. Same letter shapes, same slant, same pressure. He signs evidence tags standing at a table, a little faster than in Image 1, so equal letters differ slightly from line to line.

Exactly five lines one under another, with very large empty gaps between them, each exactly as given, letter for letter:

Вещи Л. Моро
Вещи М. Сато
Вещи Н. Харта
Вещи Э. Пирс
Вещи Г. Силвы

Every stroke is written once, not gone over twice, even ink density from the first letter to the last. No corrections. Nothing else on the paper: no ruled lines, no printed text, no boxes, no other words, no underline.
```

### HW-C8. Строки: Миллер, Уолш, Коул; «откуда взято»

Образец: `то же`. Результат: `doc_aging/hand/nb3_HW-C8.jpg`.

```
HW-C8. Image 1 shows real handwriting of one man, a county police investigator in his forties: black ballpoint pen, quick practical Russian cursive, slightly slanted to the right, small and firm. Write new lines by THE SAME HAND with the same pen on a plain white sheet, flat scan. Same letter shapes, same slant, same pressure. He signs evidence tags standing at a table, a little faster than in Image 1, so equal letters differ slightly from line to line.

Exactly five lines one under another, with very large empty gaps between them, each exactly as given, letter for letter:

Вещи Д. Миллера
Вещи К. Уолш
Вещи А. Коула
Ключ — из кармана куртки
Конверт — из медсумки

Every stroke is written once, not gone over twice, even ink density from the first letter to the last. No corrections. Nothing else on the paper: no ruled lines, no printed text, no boxes, no other words, no underline.
```

### HW-C9. Номер дела и дата, по четыре раза

Образец: `то же`. Результат: `doc_aging/hand/nb3_HW-C9.jpg`.

```
HW-C9. Image 1 shows real handwriting of one man, a county police investigator in his forties: black ballpoint pen, quick practical Russian cursive, slightly slanted to the right, small and firm, clear businesslike digits. Write new lines by THE SAME HAND with the same pen on a plain white sheet, flat scan. Same letter shapes, same digit shapes, same slant, same pressure. He fills evidence tags one after another, so every repetition differs slightly, like real repeated handwriting.

Two columns with a wide empty gap between them, four lines in each column, very large empty gaps between lines.
Left column, the same text four times, exactly, letter for letter: Дело 09-1128
Right column, the same date four times, exactly: 28.10.2009

Every stroke is written once, not gone over twice, even ink density. No corrections. Nothing else on the paper: no ruled lines, no printed text, no boxes, no other words, no underline.
```

## Варианты вида пакета (16.12, после отказа; ❓ ждут выбора автора)

NB3, 2K, бесплатно; вход у всех — `belongings/45/PB-12.jpg`, результат — `belongings/bag/BV_<метка>.jpg`. Настоящие образцы (поиск картинок:
inmate property bag, tamper evident evidence bag): плотная гладкая плёнка, цветная полоса сверху, белое поле под запись; бывают чехлы на молнии.

- **A1** — как было, PB-12. **A2** — тот же пакет, плёнка толще и глаже, несколько длинных мягких складок.
- **B1** — полицейский: красная лента, белое поле с записью вместо ярлыка. Поле закрывает верх бумажника и часов, вещи придётся опустить;
  буквы похожи на шрифт, в чистовом — рука Коннора.
- **B2** — многоразовый чехол: жёсткий прозрачный винил, тёмно-синяя кайма, латунная молния, ярлык на бегунке.

**BV-A2**
> Change only the plastic of the zip bag. It is now a NEW, thicker, smooth clear polyethylene evidence bag, 100 microns, neat and clean, hanging almost flat: same size and outline, straight side seams, same zip strip with the thin red line at the top. Almost no wrinkles: only three or four long, very soft, shallow folds that run from the corners of the wallet and from the screwdriver handle towards the side seams. Highlights are few, wide, soft and dim, with gradual edges, like a large window reflected in smooth plastic; one broad faint sheen goes diagonally over the upper left part. No small creases, no crumple, no bubbles, no sparkling spots, no cellophane look.

**BV-B1**
> Replace the zip bag with a real American police property bag of 2009, the same width and height: thick smooth clear polyethylene, almost no wrinkles, straight welded side seams with a narrow dark blue line printed along each side seam. The top 12 percent of the bag is a folded sealed flap closed with one matte dark red security tape strip across the full width, no text on the tape. Directly under the tape there is one opaque white write-on panel, full width, about 14 percent of the bag height, with three thin blue printed lines [три строки ярлыка чёрной ручкой]. No other text, no barcode, no logo, no table.

**BV-B2**
> Replace the thin zip bag with a reusable property pouch of a police evidence room, the same width and height: stiff thick clear vinyl window, smooth, edged on all four sides with a 12 mm band of dark navy blue woven nylon binding, neatly stitched with blue thread, rounded lower corners; along the top edge a sturdy metal zipper with brass teeth on a navy tape, closed, its small metal slider at the right end; the string of the tag is tied through the hole of the slider. The vinyl is stiff, so it has no creases at all: only one very gentle bulge over the things and one or two wide, soft, dim reflections with gradual edges, plus a few hairline scuffs from use.

Начало и конец у всех одинаковы: всё вне пакета и сами вещи — без изменений; настоящее фото, без нового текста и предметов.
