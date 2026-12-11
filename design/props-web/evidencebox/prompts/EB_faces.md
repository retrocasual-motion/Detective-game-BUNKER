# Грани короба вещдоков анфас — промпты NB3 (11.12.2026)

Автор 11.12: «нравится 3 вариант, только сделай боковую текстуру и фактуру более качественную, более мелкую» (вид W3,
набросок EBW-3). Порядок как у папки дела: плоская схема-вход (`tools/box_layouts.py`, только контур и места частей)
→ фото грани строго в лоб на сером → `tools/make_maps.py` (выравнивание, рельеф,
шероховатость, надписи вёрсткой). В каждом промпте — запрет «облачной», пятнистой, тиснёной фактуры.

AI Studio, Nano Banana 3, настройки по умолчанию. Вложение одно: схема `L*.png`. Кадры — вне git:
`E:/Projects/bunker-media/probes/3d/evidencebox/gen/` (`EBF-1b.jpg` … `EBF-8b.jpg`).

**Редакция «b» — принятая; ниже записана она.** Первая редакция (EBF-1…3) давала вторую картинку — набросок EBW-3
(`image2_look.jpg`) как образец состояния, и генератор перенёс с него ту самую «облачную» пятнистую фактуру, на которую
указал автор: три кадра не пошли в работу. В редакции «b» второй картинки нет (вместо фразы про Image 2 — «The object is
a part of an old white cardboard police evidence archive box.»), а к запрету пятен добавлено описание «Think of the plain
smooth white paper face…» (тон меняется только крупными мягкими переходами и пятнами с резким краем, вся фактура мельче
1 мм). Итог: мелкое волокно бумаги и линии гофра, без «облаков». Вывод для следующих вещей: образец с дефектом второй
картинкой не давать — словесный запрет слабее картинки.

## EBF-1 — стенка короба длинная, 42 × 20 см

Вход: `L1_front.png`.

```
EBF-1b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: ONE flat panel, the long front wall of the box body, 42 x 20 cm, bare cardboard only: no tape, no labels, no holes. Material: corrugated board with a white coated paper liner that has aged for many years in an archive, unevenly yellowed to ivory and pale tan. The surface must be fine and crisp: a smooth liner with very fine short paper fibres, faint regular flute lines of the corrugation about 4 mm apart just telegraphing through, tiny specks and pin-point foxing dots, a few thin hairline scratches and light grey rub marks. It must NOT look cloudy, blotchy, marbled, pebbled or leather-like: no large soft mottled patches, no embossed pattern. Think of the plain smooth white paper face of an office storage box that has simply yellowed with age: the tone changes only in large, very soft gradients and in sharp-edged stains, never in small cloud-like patches; all texture detail is smaller than 1 mm. Flute lines run vertically. A thin dried water tide-line stain with a sharp darker edge near the bottom left corner, the bottom edge and both lower corners dirtier, rubbed and slightly frayed. The top 7.5 cm strip of the panel, normally covered by the lid, is cleaner and lighter, with a faint straight horizontal tide line where the lid edge sat.
```

## EBF-2 — стенка короба короткая с прорезью-ручкой, 32 × 20 см

Вход: `L2_side.png`.

```
EBF-2b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: ONE flat panel, the short side wall of the box body, 32 x 20 cm, bare cardboard, with one die-cut oblong hand hole with rounded ends (9 x 3 cm) placed exactly as the dark shape in the diagram. Through the hole only darkness is seen; the cut edge of the hole shows the thickness of the corrugated board and is greyed and polished by hands, with a soft dirty halo of finger grime around it. Material: corrugated board with a white coated paper liner that has aged for many years in an archive, unevenly yellowed to ivory and pale tan. The surface must be fine and crisp: a smooth liner with very fine short paper fibres, faint regular flute lines of the corrugation about 4 mm apart just telegraphing through, tiny specks and pin-point foxing dots, a few thin hairline scratches and light grey rub marks. It must NOT look cloudy, blotchy, marbled, pebbled or leather-like: no large soft mottled patches, no embossed pattern. Think of the plain smooth white paper face of an office storage box that has simply yellowed with age: the tone changes only in large, very soft gradients and in sharp-edged stains, never in small cloud-like patches; all texture detail is smaller than 1 mm. Flute lines run vertically. Bottom edge and lower corners rubbed and slightly frayed. The top 7.5 cm strip, normally covered by the lid, is cleaner and lighter, with a faint straight tide line where the lid edge sat.
```

## EBF-3 — верх крышки, 42,8 × 32,8 см

Вход: `L3_top.png`.

```
EBF-3b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: ONE flat panel, the top of the box lid, 42.8 x 32.8 cm, bare cardboard only: no tape, no labels. Material: corrugated board with a white coated paper liner that has aged for many years in an archive, unevenly yellowed to ivory and pale tan. The surface must be fine and crisp: a smooth liner with very fine short paper fibres, faint regular flute lines of the corrugation about 4 mm apart just telegraphing through, tiny specks and pin-point foxing dots, a few thin hairline scratches and light grey rub marks. It must NOT look cloudy, blotchy, marbled, pebbled or leather-like: no large soft mottled patches, no embossed pattern. Think of the plain smooth white paper face of an office storage box that has simply yellowed with age: the tone changes only in large, very soft gradients and in sharp-edged stains, never in small cloud-like patches; all texture detail is smaller than 1 mm. Flute lines run along the short side. A thin even film of grey archive dust with two or three faint wiped finger tracks, a few faint ring-free scuffs, edges and four corners slightly darker, rubbed and softened, one corner dented. Yellowing is stronger toward the edges.
```

## EBF-4 — борта крышки с синей полосой: длинный 42,8 × 7,5 и короткий 32,8 × 7,5 см

Вход: `L4_rims.png`.

```
EBF-4b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: TWO separate flat cardboard strips placed exactly as in the diagram, the long rim and the short rim of the box lid, each 7.5 cm high. Each strip is white aged cardboard with one printed dark navy-blue band running along its whole length, placed as in the diagram; the band is offset-printed ink on the cardboard, matte, slightly faded and rubbed, with tiny scuffs where the white liner shows through at the edges of the strip only. Material: corrugated board with a white coated paper liner that has aged for many years in an archive, unevenly yellowed to ivory and pale tan. The surface must be fine and crisp: a smooth liner with very fine short paper fibres, faint regular flute lines of the corrugation about 4 mm apart just telegraphing through, tiny specks and pin-point foxing dots, a few thin hairline scratches and light grey rub marks. It must NOT look cloudy, blotchy, marbled, pebbled or leather-like: no large soft mottled patches, no embossed pattern. Think of the plain smooth white paper face of an office storage box that has simply yellowed with age: the tone changes only in large, very soft gradients and in sharp-edged stains, never in small cloud-like patches; all texture detail is smaller than 1 mm. Flute lines run vertically. The lower edge of each strip is the free rim of the lid: slightly frayed, with a few small nicks.
```

## EBF-5 — красная лента-печать, две полосы 5 × 33 см

Вход: `L5_tape.png`.

```
EBF-5b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: TWO separate strips of red security sealing tape, each 5 cm wide, lying flat, placed exactly as in the diagram. Plain solid signal-red matte paper-vinyl tape, no print at all. Aged for years: colour slightly faded and uneven, fine cross wrinkles, a few small trapped air bubbles and creases, tiny scuffs, edges slightly darker with dust stuck to the adhesive, one end of each strip cut straight and the other end torn by hand. Very fine surface detail, not blotchy.
```

## EBF-6 — чистая пожелтевшая наклейка-ярлык, 17 × 8,6 см

Вход: `L6_label.png`.

```
EBF-6b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: ONE blank rectangular paper sticker label with slightly rounded corners, 17 x 8.6 cm, completely empty. Smooth matte white label paper that has yellowed with age to cream, slightly darker and tanned toward the edges, with a few pin-point foxing dots and one faint small stain; perfectly flat, no folds, no curl, no shadow, very fine paper texture.
```

## EBF-7 — нутро короба: дно изнутри, 42 × 32 см

Вход: `L7_inside.png`.

```
EBF-7b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: ONE flat panel, the inside bottom of the empty box seen from above, 42 x 32 cm: unprinted natural brown kraft corrugated board, made of four folded flaps that meet in straight seams (two long flaps meeting along the middle), with the visible flap edges showing board thickness. Aged: dry, slightly darkened, fine kraft paper fibres, faint flute lines about 4 mm apart, a little grey dust and a few small scuffs and dents left by heavy objects. Fine and crisp surface, not blotchy.
```

## EBF-8 — дно короба снаружи, 42 × 32 см

Вход: `L8_bottom.png`.

```
EBF-8b. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. The object is a part of an old white cardboard police evidence archive box. Make a real studio photograph, exactly straight on (orthographic, no perspective, no tilt), on a plain neutral mid-grey background, in soft even shadowless light with no glossy highlights, edges parallel to the frame, same margins as in the diagram, sharp focus across the whole frame. No text, no print, no letters, no numbers, no handwriting, no stamps, no barcodes anywhere. Subject: ONE flat panel, the outside bottom of the box, 42 x 32 cm, bare cardboard: four folded flaps that meet in straight seams (two long flaps meeting along the middle). Material: corrugated board with a white coated paper liner that has aged for many years in an archive, unevenly yellowed to ivory and pale tan. The surface must be fine and crisp: a smooth liner with very fine short paper fibres, faint regular flute lines of the corrugation about 4 mm apart just telegraphing through, tiny specks and pin-point foxing dots, a few thin hairline scratches and light grey rub marks. It must NOT look cloudy, blotchy, marbled, pebbled or leather-like: no large soft mottled patches, no embossed pattern. Think of the plain smooth white paper face of an office storage box that has simply yellowed with age: the tone changes only in large, very soft gradients and in sharp-edged stains, never in small cloud-like patches; all texture detail is smaller than 1 mm. Flute lines run along the short side. This is the dirtiest face: grey-brown shelf dirt rubbed into the surface in long parallel drag marks, the white liner worn through to grey-brown board along the edges and at the four corners, a dried water stain with a sharp tide line covering one corner.
```
