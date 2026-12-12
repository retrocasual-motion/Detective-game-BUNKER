# N3-5 — кадр 24-08 (кабинет), промпт под Nano Banana 3

Автор 08.12: «оптимизируем промпт конкретно для Nano Banana 3, максимально качественно». Основа — задание Pro
(`job_CF.json`, CF_24-08) и всё, что знаем после пилота: Pro сделал бирюзу **зелёной** (в рендере пол бирюзовый —
модель приняла цвета рендера за краску), кадр светлее и площе эталона, добавил потолочный плафон, которого в эталоне нет.

Что взято из руководства Google по Nano Banana (aistudio.google.com/docs/image-generation, «Best practices»):
сначала **цель и контекст**; **роль каждой картинки** явно; **по шагам** для сложной сцены; **точные описания** вещей и
мест в кадре; **позитивные формулировки** вместо «нет X» («экран выключен — чёрный» вместо «без текста»);
**язык камеры**; для правок — «оставь всё остальное как есть». Модель понимает глубину сцены, держит до 10 вещей
с высокой точностью; пропорции задавать точно (4:3).

Что изменено против задания Pro:
1. Цвета рендера объявлены **метками**, а не краской; каждому серому блоку названа вещь и место.
2. Бирюза названа точно: тёмная «петролевая» сине-зелёная, ближе к синему, **не зелёная**.
3. Свет описан по эталону: тёплый, приглушённый, бра у свода на левой стене + настольная лампа, потолочного плафона нет;
   вспышка W210 — поверх, только ближнее.
4. Сборка по шагам: камера → оболочка комнаты → мебель → вещи на столе → свет → «как снято».
5. Канон 24-08 тот же (опись 25, A-281). Раздел стен — пока ~1 м, как в эталоне (LV-15 — отдельно, правкой).

Картинки: 1) `N3-5a_render_24-08.jpg` (серый рендер с камеры кадра); 2) `N3-5b_EYE_kabinet.png` (принятый вид, полное
разрешение 2528 × 1696 — у Pro был JPEG 1800 px).

Настройки: System instructions — «BUNKER photo» (из `LV15_EDITS.md`); Images only; **Aspect ratio 4:3**; 2K;
Opaque; Thinking **High**; Google Search и Image search — выкл.; новый чат.

```
N3-5. Goal: one photograph for a detective game's case file — the engineer's quick snapshot of the director's office in an underground Cold War shelter, taken from the office doorway on the morning of 13 October 2009, before the room was sealed. The player studies this photo closely, so the room must be exactly as described, believable and unmistakably the same office as in Image 2.

Image 1 is a grey 3D layout render from the exact camera of this photo. Use it only for geometry: camera position (standing in the doorway, eye height 1.62 m), wide-angle lens (about 30 mm equivalent), framing, perspective, the walls, and the position, size and shape of every block. Its colours are only labels — ignore them completely: the blue-green strips on the floor are just floor, the yellowish area is the rug. Its ceiling is simplified as flat.

Image 2 is the accepted photo of this very office. Take from it the look of the place: the low barrel-vaulted ceiling with painted pipes running along the right side of the vault, the warm greige painted concrete walls, the lower wall painted deep petrol teal (dark blue-green, clearly bluish, not green) up to about 1 metre with three thin light stripes along its top, the dark plank floor, the beige sisal rug with a grey-green border, the dark reddish mahogany furniture, the brown leather chair, the brass lamp, the light switch beside the plan.

Build the photo step by step:
1. Camera and room: exactly the framing of Image 1, 4:3. The room is 4.6 m wide and 7.2 m deep; the walls are 2.3 m high and the vault rises above them as in Image 2.
2. Furniture, at the blocks of Image 1: the large dark mahogany pedestal desk in the middle by the far wall (the brown box in the centre); the brown leather high-back executive chair behind it (the grey box behind the desk); on the left wall the tall dark mahogany cabinet with glass doors, plain binders with blank spines on its shelves (the tall dark block on the left); on the right a small mahogany side table (the brown box on the right) with a grey office inkjet printer on it (the white box on top); on the floor by the cabinet, in the left foreground, a dark nylon travel bag, unzipped and open, half packed (the grey box at the bottom left); on the far wall, left of the desk, the framed evacuation plan — a plain line drawing of a floor plan in a thin dark frame (the white rectangle).
3. On the desk: a flat computer monitor with its screen switched off and black, a keyboard, a closed laptop, a closed blue ring-binder folder, the brass banker's-style desk lamp switched on, a pen holder, a small beige desk telephone for internal calls.
4. Light, as in Image 2: dim, warm and moody — one small wall lamp high on the left wall under the vault and the brass desk lamp make warm pools; the corners and the far ends of the walls fall into deep warm shadow; the vault is softly lit from below. On top of that the camera's small built-in flash fires straight on: the rug and things nearest to the camera are a little brighter, the glossy wood, leather and glass get small hard flash highlights, and things cast short hard shadows right behind them. The room's own lamps still shape the picture — contrasty, with deep corners, not washed out.
5. The photo itself: a 2009 consumer compact camera (Sony Cyber-shot W210 class), handheld, quickly taken — horizon tilted about 2 degrees, moderate colour noise in the shadows, slight JPEG softness, real photographic micro-texture on wood, leather, paint and fabric.

Everything in the room is what an office in use for two weeks looks like and nothing more: the walls are bare except the plan and the switch; the screen is black; binders, plan and labels are unreadable; the floor holds only the rug, the furniture and the bag; there are no people. The colours stay natural, like Image 2, without a teal-and-orange film look.
```
