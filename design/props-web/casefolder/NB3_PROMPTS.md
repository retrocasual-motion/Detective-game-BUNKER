# Папка дела — промпты NB3

Nano Banana 3 в Google AI Studio (Claude in Chrome), 11.12.2026. Картинки — вне git:
`E:/Projects/bunker-media/probes/3d/casefolder/gen/`. Разметки-входы — плоские цветные схемы (контур, пропорции,
места частей), делались кодом; надписей в генерациях нет — их кладёт вёрстка (`tools/make_maps.py`).

## FD-1 — лицо, первая проба

- Аккаунт: `/u/1/`. Вход: FD_layout_front.png (разметка с шумом).
- Итог: **отклонён**: генератор повторил шум разметки — картон вышел «пробкой».

```
FD-1. The attached image is a flat layout guide: use it only for proportions, placement of the parts and base colours, not for the final look. Make a real photograph of this object: a closed, used pressboard case file folder (classification folder), letter size, portrait, photographed exactly straight from above (orthographic top-down view, no perspective, no tilt), lying on a plain opaque neutral mid-grey seamless background, in soft even shadowless light-tent studio light, no glossy highlights, the whole folder in frame with the same margins as in the guide, edges parallel to the frame. Materials: the cover is heavy kraft-brown pressboard with a fine pebbled felt-like surface and visible paper fibres; the left spine is a 3 cm strip of navy-blue book cloth reinforcement tape with a visible woven weave that wraps around the folded edge; one smooth white paper sticker label in the upper part of the cover, completely blank, with slightly rounded corners and one corner barely lifting; one blank white paper index tab sticking out about 1.3 cm on the right edge near the top. Wear of a folder handled daily for two weeks in an office: softened slightly rounded corners, lightly scuffed edges where the brown fibre is a little lighter, a few faint handling marks and fine scratches, the board very slightly uneven. No stains, no coffee rings, no white blotches, no tears, no writing, no text, no letters, no logos, no stamps, no clips, no rubber bands, nothing else in the frame. Keep exactly the proportions and placement from the guide: spine on the left, label size and position, tab position. Photorealistic, sharp over the whole surface, very high material detail.
```

## FD-2 — лицо

- Аккаунт: `/u/0/` (лимит `/u/1/` исчерпан). Вход: FD_layout_front_flat.png (плоские цвета).
- Итог: принят: `gen/FD2_front.jpg`.

```
FD-2. The attached image is a flat colour diagram: use it only for the outline, proportions and placement of the parts. Its flat colours are placeholders, not textures. Make a real studio photograph of this object: a closed, used pressboard case file folder (classification folder with a cloth-reinforced spine), letter size, portrait, photographed exactly straight from above (orthographic top-down view, no perspective, no tilt), lying on a plain opaque neutral mid-grey seamless background, in soft even shadowless light-tent light, no glossy highlights, the whole folder in frame with the same margins as in the diagram, edges parallel to the frame. Materials as on a real one: the cover is dense smooth kraft-brown pressboard, an even warm brown tone with fine short paper fibres and tiny darker flecks that are visible only up close, a slight calendered smoothness; it must NOT look cloudy, blotchy, mottled, pebbled or like cork. The left spine is a 3 cm strip of navy-blue book-cloth reinforcement tape with a fine visible woven weave, wrapping around the folded edge, its inner edge straight and glued flat. One smooth white paper sticker label in the upper part of the cover, completely blank, with slightly rounded corners, one lower corner barely lifting. One blank off-white index tab, part of the back cover, sticking out about 1.3 cm on the right edge near the top. Wear of a folder handled every day for two weeks in a police office: softened slightly rounded and a little frayed corners, edges rubbed so the brown fibre is a bit lighter and fuzzier there, a pressed score line parallel to the spine about 1 cm to the right of the cloth where the cover bends, a few fine hairline scratches and faint rub marks, a slightly darker hand-polished area near the lower right edge where it is picked up, the board very slightly warped. No stains, no coffee rings, no white blotches, no tears, no writing, no text, no letters, no logos, no stamps, no clips, no rubber bands, nothing else in the frame. Photorealistic, sharp over the whole surface, very high material detail.
```

## FD-3 — оборот

- Аккаунт: `/u/0/`. Вход: FD_layout_back_flat.png + FD2_front.jpg как образец материала.
- Итог: принят: `gen/FD3_back.jpg`.

```
FD-3. Image 2 is a real photograph of the front of a pressboard case file folder. Image 1 is a flat colour diagram of the BACK of the same folder: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. Make a real studio photograph of the back cover of this same folder, turned over: the same dense smooth kraft-brown pressboard with fine fibres and tiny flecks, the same navy-blue woven book-cloth spine strip, now on the RIGHT side, about 3 cm wide, and the index tab (part of this back cover, same kraft board, no white paper on this side) sticking out about 1.3 cm on the LEFT edge near the top. There is NO label and nothing glued on the back. Same camera and light as image 2: exactly straight from above, orthographic, no perspective, plain opaque neutral mid-grey seamless background, soft even shadowless light, the whole folder in frame with the same margins as in the diagram, edges parallel to the frame. Wear like image 2 but its own, as on the side that slides on desks: softened slightly frayed corners, edges rubbed a little lighter, a pressed score line parallel to the spine about 1 cm from the cloth, more fine long hairline scratches and faint rub marks across the board from sliding on tables, the board very slightly warped. No stains, no coffee rings, no white blotches, no tears, no writing, no text, no letters, no logos, no stamps, no labels, no clips, nothing else in the frame. Photorealistic, sharp over the whole surface, very high material detail.
```

## FD-4 — торец: кромка картона — листы — кромка картона

- Аккаунт: `/u/0/`. Вход: FD_layout_edge.png (полосы).
- Итог: принят: `gen/FD4_edge.jpg`.

```
FD-4. The attached image is a flat colour diagram: use it only for the placement and proportions of the horizontal bands; its flat colours are placeholders, not textures. Make a real macro photograph, exactly side-on (orthographic, no perspective), of the fore-edge of a closed kraft pressboard file folder with a stack of office paper inside. All layers run perfectly horizontal and continuous across the full width of the frame, from the left border to the right border, with no ends, no corners and no gaps visible. From top to bottom as in the diagram: plain opaque neutral mid-grey background; the cut edge of the top cover board (dense kraft-brown pressboard, fibrous slightly fuzzy cut edge, about one millimetre thick in reality); a stack of about fifteen sheets of white and off-white office paper seen edge-on, the sheet edges slightly uneven, a few sheets a little yellowed, thin dark gaps between some sheets; the cut edge of the bottom cover board, same kraft pressboard; plain mid-grey background. Soft even frontal light, no hard shadows, sharp focus over the whole frame, very high material detail. No text, no labels, no clips, nothing else.
```

## FD-5 — лицо второй папки (свой износ)

Статус 11.12: в 10:26 на обоих аккаунтах (`/u/0/` и `/u/1/`) был дневной лимит NB3; после сброса в 11:06 получено на `/u/1/` с первой попытки — `gen/FD5_front.jpg` (1752 × 2336). Принято в сборку: залом нижнего правого угла, двойная линия биговки у корешка.
Вложения: `FD_layout_front_flat.png` (разметка), `FD2_front_ref.jpg` (принятая обложка — образец материала).

```
FD-5. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. Image 2 is a real photograph of another folder from the same box. Make a real studio photograph of a DIFFERENT copy of the same kind of closed pressboard case file folder: the same dense smooth kraft-brown pressboard with fine fibres and tiny flecks, the same navy-blue woven book-cloth spine strip on the left, about 3 cm wide, the same smooth white completely blank paper sticker label in the same place, the same blank off-white index tab sticking out about 1.3 cm on the right edge near the top. Same camera and light as image 2: exactly straight from above, orthographic, no perspective, plain opaque neutral mid-grey seamless background, soft even shadowless light, the whole folder in frame with the same margins as in the diagram, edges parallel to the frame. It must NOT repeat the marks of image 2. This copy is the most used one and has its own wear: the lower right corner was bent up once and pressed back, leaving a short diagonal crease about 2 cm long; the bottom edge is rubbed a little lighter and fuzzier; the pressed score line parallel to the spine about 1 cm from the cloth is deeper, with a second fainter line beside it from being opened wide; two or three fine hairline scratches in the lower half; the label lies perfectly flat. No stains, no coffee rings, no white blotches, no tears, no writing, no text, no letters, no logos, no stamps, no clips, nothing else in the frame. Photorealistic, sharp over the whole surface, very high material detail.
```

Сборка: `make_maps.py` берёт `FD2_front.jpg` для папки 1, `FD5_front.jpg` для папки 2, `FD6_front.jpg` для папки 3 (нет своей — первая);
у каждой папки свои `front<N>_a/_n/_r`.

## FD-6 — лицо третьей папки (свой износ)

Статус 11.12, 11:08: получено на `/u/1/` с первой попытки — `gen/FD6_front.jpg` (1752 × 2336). Принято в сборку: смягчённый верхний правый угол, нитки у низа корешка, одна волосяная царапина.
Вложения те же, что у FD-5.

```
FD-6. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. Image 2 is a real photograph of another folder from the same box. Make a real studio photograph of a DIFFERENT copy of the same kind of closed pressboard case file folder: the same dense smooth kraft-brown pressboard with fine fibres and tiny flecks, the same navy-blue woven book-cloth spine strip on the left, about 3 cm wide, the same smooth white completely blank paper sticker label in the same place, the same blank off-white index tab sticking out about 1.3 cm on the right edge near the top. Same camera and light as image 2: exactly straight from above, orthographic, no perspective, plain opaque neutral mid-grey seamless background, soft even shadowless light, the whole folder in frame with the same margins as in the diagram, edges parallel to the frame. It must NOT repeat the marks of image 2. This copy is the thickest and heaviest one and has its own wear: the upper right corner is slightly rounded and softened from handling; a faint shallow pressure dent about 4 cm long runs diagonally in the upper right quarter, as if something heavy lay on it; the right edge is rubbed a little smoother and slightly darker from fingers; the cloth of the spine has a few short frayed threads at its bottom end; one single fine hairline scratch near the middle; the label lies perfectly flat. No stains, no coffee rings, no white blotches, no tears, no writing, no text, no letters, no logos, no stamps, no clips, nothing else in the frame. Photorealistic, sharp over the whole surface, very high material detail.
```

## FD-7 — изнанка передней обложки (для открытой папки)

Статус 11.12, 12:05: получено на `/u/1/` с первой попытки — `gen/FD7_inside.jpg` (1752 × 2336). Принято в сборку: картон, чистый кремовый лист,
синяя тканевая лента 2 см у корешка (справа), скруглённые углы слева; текста, зажимов и пятен нет. Перечень листов накладывает `make_maps.py`.
Вложения: разметка `FD_layout_inside_flat.png` (Image 1) и `FD2_front_ref.jpg` (Image 2).

```
FD-7. Image 1 is a flat colour diagram: use it only for the outline, proportions and placement of the parts; its flat colours are placeholders, not textures. Image 2 is a real photograph of the front of a pressboard case file folder. Make a real studio photograph of the INSIDE face of the front cover of this same folder, with the folder opened flat and only this one cover board in frame. The board is the same dense smooth kraft-brown pressboard with fine fibres and tiny flecks, on the inside a little cleaner than outside. Along the RIGHT edge (the hinge side) runs a strip about 2 cm wide of the same navy-blue woven book-cloth reinforcement tape, glued flat, its inner edge straight. Glued onto the board, placed as in the diagram: one large sheet of plain off-white office paper, a contents list form that is COMPLETELY BLANK: no printing, no ruling, no lines, no text. It was pasted in by hand: edges straight, the sheet lies flat, very slight glue rippling near two edges, one lower corner barely lifting, one faint soft handling crease, the paper an even warm off-white. Same camera and light as image 2: exactly straight from above, orthographic, no perspective, plain opaque neutral mid-grey seamless background, soft even shadowless light, the whole cover in frame with the same margins as in the diagram, edges parallel to the frame. Wear of a folder opened every day for two weeks: softened slightly rounded corners on the left free side, edges rubbed a little lighter, a pressed score line parallel to the hinge about 1 cm from the cloth, one or two faint thumb rub marks on the board near the free edge. No index tab on this cover, no metal fasteners, no prongs, no clips, no punched holes, no pockets. No stains, no coffee rings, no white blotches, no tears, no writing, no text, no letters, no numbers, no logos, no stamps, nothing else in the frame. Photorealistic, sharp over the whole frame, very high material detail.
```
