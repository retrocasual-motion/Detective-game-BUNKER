# MK · медкабинет: 39-2 коробки на столе, правка 39-1 — 13.12.2026
Автор 13.12: «Давай этот второй кадр… реалистично… не на полу, а где-то в медкабинете, в той же самой комнате».
Место: стол медика, под настольной лампой, перед лотком — ближайшая ровная поверхность к шкафу, есть свет; следователь вынул коробки и поставил, чтобы снять надписи. 39-1 снят раньше: там коробки ещё на полке.
Образцы (Bing, «vitamin supplement box 30 stick packs»): стоячая картонная пачка, крышка-клапан сверху; спереди крупно название, на торце партия и штрихкод, сзади состав и контакты. Размер 11 × 14 × 8 см.
Печать и макет — `medkab_39/box_art.py`; входы — `.preview/nb3/in/mk/MK1_*`.

| По канону | Откуда |
|---|---|
| три коробки: 0417 (4 стика), 0418 (16), 0418 пустая | A-308 |
| белые, зелёная полоса, знак HW-F2, «Комплекс для изоляции: витамин D, кальций, магний. 30 стиков» | 39 фото 2 |
| 0417: на торце белая наклейка «партия 0417» другим шрифтом; нет голограммы, штрихкода, срока | L933 |
| 0418: «Партия 0418 · HW-09 · годен до 03.2011», голограмма, штрихкод | L933 |
| сзади состав без молока, хранение, «Горячая линия HealthWay · справки по партиям 1-800-555-0120» | 39 фото 3, A-248, A-309 |
| стол, лампа, лоток, клавиатура, стена — как на 39-1 | FINAL 39-1 |
| нет: X-17, HEXON, молока в составе, рассыпанных стиков | — |

```
MK-1. Take one more photo in a real series. Image 2 is a photo of the medic's desk in an underground bunker medical room, 2009. Ten minutes later, same camera, same room, same light, the investigator took three small medicine cartons out of the glass cabinet, stood them on the left part of this desk under the lit desk lamp, and photographed them close up, standing at the desk and leaning a little over it. Image 1 is a grey 3D layout of exactly this view: copy its camera angle, framing, and the size, position and rotation of every box; it shows only geometry, not the look. Image 3 is the flat printing of the cartons: front side, back side, end of the genuine box, end of the other box.
The desk and everything behind the boxes come from image 2, now closer: the same worn orange-brown wooden desk top with its front edge at the bottom of the picture; the round pale base of the swing-arm lamp on the left; the same two-level pale green paper tray with a few papers directly behind the middle box; the left end of the same beige keyboard on the right; behind them the same dark teal painted wall. The background is slightly out of focus. The lamp itself is above the frame; its warm light falls on the boxes from the upper left and makes soft real shadows on the wood.
The cartons are real folded white cardboard boxes, 11 x 14 x 8 cm, matte coated board, with a tuck-in lid on top. All printing is copied exactly from image 3, letter for letter, in Russian, same fonts, same layout, following the perspective of each side, as in image 1.
1) Front left box: its back side and its right end are visible. On the end there is a plain white self-adhesive paper label with typewriter text "партия 0417", stuck by hand, a tiny bit crooked, one corner slightly lifted; nothing else printed on this end except the small logo and the green stripe. The box has been opened: the lid is closed loosely, its edge raised a few millimetres.
2) Front right box: its back side and its right end are visible. On the end: "Партия 0418", "HW-09", "годен до 03.2011", a barcode, and a small square silver rainbow hologram sticker glinting in the light. Also opened before, lid closed loosely.
3) Middle box behind them: front side visible, lid open and standing up, the box is empty inside.
Light everyday wear: softened corners, a small dent, slight waviness of the cardboard; clean, no dirt, no stains.
No sticks, no pills, no hands, no people, no evidence markers, no other text anywhere.
Look: an ordinary photo from a 2009 DSLR, 35 mm lens, natural contrast with deep shadows, fine sensor noise, real paper and wood texture; not a render, not a product shot, not smoothed.
```
- **MK-1** → `nb3/MK-1_39-2.jpg` (ULTRA): стол, лампа, лоток, клавиатура как на 39-1 ✅; печать без ошибок ✅; ❌ мелкая псевдострока на верху наклейки 0417 → код.

```
MK-2. Edit Image 1, a crop of a photo of a glass medicine cabinet in a bunker medical room. Keep the whole picture exactly as it is: camera, framing, cabinet frame, glass doors, lock, shelves, the things on the upper shelf, the soap bottle behind the glass, the room door with its handle on the right, light, colours and noise. Change only one thing: the two big white archive boxes on the middle shelf are far too large. Remove them completely and put on the same glass shelf, in the same place, three small medicine cartons like the ones in Image 2: white folded cardboard, 11 cm wide, 14 cm high, 8 cm deep, thin green stripe near the bottom, small round green logo. They are only as tall as the white medicine packs on the upper shelf, about half the height of the old boxes. They stand upright in a slightly uneven row along the shelf, seen through the glass doors and through the open side, about 25 cm in front of the back wall, with small gaps between them; their fronts face the glass doors on the left, so from here we see them from the side and a little from above. Behind and around them, where the big boxes were, continue the empty glass shelf with its reflections, the pale back wall of the cabinet, and the white sink and teal wall seen through the glass on the left. The print on the cartons is too small to read. Soft shadows and faint reflections of the cartons on the glass shelf. No other objects.
```
- **MK-2** → `nb3/MK-2_39-1_cab.jpg`: размер коробок ✅; ❌ полка поднята (лишняя полка — конструкцию не менять), у всех трёх «0417». → MK-3: вырезка ниже (видна кромка прежней полки), печать торцов — кодом.
- **MK-3** → `nb3/MK-3_39-1_cab.jpg`: полка на своём месте, три маленькие коробки ✅; вне зоны коробок NB кадр не тронул; вклеено в 39-1, печать — `medkab_39/reprint.py`.
