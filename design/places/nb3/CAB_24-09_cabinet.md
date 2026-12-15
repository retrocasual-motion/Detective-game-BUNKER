# CAB · 24-09 · шкаф кабинета крупно (кадр Дэна 9, 13.10) — 11.12.2026

Решение автора 11.12 (DC-A): опись 25 убирается; «пять дел и место на шестое» — крупным кадром шкафа у Дэна.
Условие: «абсолютно такой же, просто крупный кадр шкафа с другого ракурса, чтобы не поплыли вещи». Список канона и
галочки — `design/places/FINAL_FRAMES.md`, 24-09. Генерации — Claude через Claude in Chrome, AI Studio `/u/1/`
(Images only, 4:3, 2K, Opaque, Thinking High, Grounding выкл.), временный чат. Картинки — `case_frames/nb3/`.

Референсы: `ref_24-08_full.jpg` (принятый 24-08, 2400 × 1800) и `ref_24-08_cabinet.jpg` (вырезка шкафа из 24-08 в 100 %).

```
CAB-1. Image 1 is a photo taken by the site engineer in an underground office a moment ago, with a compact digital
camera and its flash. Image 2 is a crop of the same photo showing the tall wooden cabinet on the left wall. Take the
next photo with the same camera, same flash, same moment: the engineer stepped closer and now stands in front of the
cabinet, a little to the right of it, camera at chest height, aimed at the open cabinet so the open shelves fill most
of the frame (...). This is the SAME cabinet with EXACTLY the same contents in the same places, only seen closer and
from a slightly different angle: top shelf - the same stack of spiral notebooks and the same grey stapler, nothing
else; middle shelf - the same five black-and-grey lever arch binders (...): three binders on the left, then an empty
space exactly one binder wide, then two binders, then the same three beige toner boxes stacked on the right; lower
open shelf - the same single closed cardboard box with a hand hole, nothing else. (...) Leave the white binder labels
blank (no letters, no numbers - text is added later). Do not add, remove, move or restyle anything (...).
```
(полный текст — в чате; выше сокращено (...) без смены смысла)

- **CAB-1** (`CAB-1_1.jpg`): шкаф, дверцы, 3 + место + 2 папки, тонер, стена, бра — как на 24-08 ✅; коробка внизу
  по центру ❌, тетради отъехали от левой стенки ❌.
- **CAB-2** (тот же чат: «сдвинь коробку и тетради к левой стенке, как на референсе»): ✅ обе; прорези-ручки у
  коробки нет ❌.
- **CAB-3** («добавь прорезь»): прорезь есть, но коробка стала уже и выше ❌ — отклонён.
- **CAB-4** — красная рамка 640,1410,900,1520 на CAB-2 (`nb_region_edit.py`): прорезь ✅, вне рамки NB тронул
  в среднем на 2,7 (99 % — 12,7), вклеена только зона рамки → `CAB-4_paste.png`.
- Свет: NB3 светлее 24-08 (L 73 против 49) → `CAB-4_grade.png`: гамма 1,35, спад вспышки к краям, чуть теплее.
- Коды: `design/places/spine_codes.py CAB-4_grade.png … 490,720,1240,975` → `CAB-4_grade_codes.png` =
  `PENDING/24/24-09_2K_codes.png`.

**Выбор автора 11.12: свет 2** (как на 24-08, `CAB-4_grade.png`).

**4K (11.12).** SeedVR2 7B fp16, `--resolution 3000 --max_resolution 4000`, color_correction lab, VAE tiled
(нужен `PYTHONUTF8=1`, иначе падает на эмодзи в консоли) → `case_frames/upscale/UPA_24-09.png` 4000 × 3000.
В 100 % апскейлер дорисовал (поправлено `design/places/fix_2409.py SRC OUT CAB-4_grade.png`):
- в пустом месте полки из волокна задней стенки — тёмный овальный контур, как «след» вынутой папки ❌ (ложная улика):
  тон стенки взят из 2K и сглажен вдоль волокна, зерно — с задней стенки верхней полки;
- бледная псевдонадпись на тёмной боковине нижней коробки — залита тоном боковины;
- псевдоклеймо на плечах трёх петель и знаки на табличке под лампой — участки из 2K (нижняя петля размыта).
Сверка с 2K после чистки: размытая разница средняя 0,8, максимум 10,7 — новых предметов и сдвигов нет.
Коды — `spine_codes.py … 490,720,1240,975` на 4K → `PENDING/24/24-09_4K_codes.png`. **Автор 11.12: «берем» → `FINAL/24/24-09.png`.**
