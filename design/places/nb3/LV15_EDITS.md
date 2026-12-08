# Nano Banana 3 в AI Studio — проба 1: правки LV-15 (раздел стен 1,5 м)

Автор 08.12: раздел стен везде ~1,5 м (LV-15). Принятые кадры показывают ~1 м — пробуем, как Nano Banana 3
(AI Studio, вручную у автора) правит готовый кадр, ничего больше не трогая. Файлы — `.preview/nb3/` главной папки.

## Настройки (одинаковые для N3-1…3)

| Поле | Значение | Почему |
|---|---|---|
| Model | Nano Banana 3 | — |
| System instructions | текст ниже, сохранить как «BUNKER photo» | общие правила проекта один раз, не в каждом промпте |
| Output format | **Images only** | нужен только кадр; болтовня не нужна |
| Aspect ratio | **Auto** | при правке сохраняет пропорции исходника |
| Resolution | **2K** | как у прежнего генератора (nbpro 2K) — честное сравнение; 4K — потом для принятого |
| Background | **Opaque** | прозрачность не нужна |
| Thinking level | **High** (по умолчанию Medium) | точная правка важнее скорости |
| Grounding with Google Search | **выкл.** | иначе тянет чужие картинки из сети |
| Image search | **выкл.** | то же |
| Add stop sequence | пусто | — |

Каждый кадр — **новый чат** (иначе прошлые картинки влияют).

## System instructions

```
You edit and make photos for a 2009 detective case file set in a Cold War shelter (bunker). Everything must look like a real, unretouched 2009 photograph: real photographic micro-texture, natural noise, no CGI look, no smoothing. Never add readable text, logos, people, extra doors or objects that were not asked for. When asked to edit a photo, change only what is asked and keep everything else identical — same camera, framing, objects, light, shadows, colours and grain.
```

## N3-1 — кабинет, пилот 24-08 (одна картинка: N3-1_kabinet.png)

```
N3-1. Edit this photo. Change only the wall paint: the teal lower part of the walls now reaches about 1.5 metres above the floor (shoulder height) instead of about 1 metre, on every wall. The three thin light stripes move up with it and stay along the top edge of the teal paint, with the same width, spacing and colours. The new paint line is level on each wall and follows the room's perspective; the camera is at about 1.6 m, so the line looks almost horizontal across the photo. The added teal is the same flat matt paint with the same colour and wear, lit by the same lamps — brighter where the wall is brighter, darker in the corners. Where the old stripes were there is now plain teal paint with no trace of them. The framed plan and the switch stay exactly where they are; the paint line simply passes behind the frame. Everything else stays identical: furniture, lamp, lamps on the walls, ceiling, floor, carpet, light, shadows, camera, framing, colours and grain. Add or remove nothing.
```

## N3-2 — медкабинет, пилот 39-1 (две картинки: N3-2a_medkab.png, потом N3-2b_maket.png)

```
N3-2. Edit the first photo. The second image is a rough mock-up of the result made by hand: it shows where the teal lower wall paint should end now — about 1.5 metres above the floor (shoulder height) — with the three thin light stripes along its top. Make the first photo look like that, but as a clean real photograph: straight, even stripes with crisp edges (no stair-stepping), the added teal the same flat matt paint with the same colour and wear, lit by the same lamps, no trace of the old stripes lower down, nothing showing through the glass of the cabinet. Everything else stays identical to the first photo: couch, desk, chair, monitor, copier, glass cabinet, key board, door, lamps, ceiling, floor, light, shadows, camera, framing and grain. Add or remove nothing.
```

## N3-3 — шахта лестницы, принятый 22-02 (две картинки: N3-3a_shahta.png, потом N3-3b_render.jpg)

```
N3-3. Edit the first photo, a forensic photo of a stair shaft. The second image is a grey 3D layout render from the same camera after a repaint: in it, the olive lower wall paint of the shaft reaches about 1.55 metres above the floor and the steps (shoulder height), with three thin light stripes along its top. Repaint the walls of the first photo the same way: the olive paint goes up to where the render shows it on every visible wall, including the wall along the flight, where the paint line runs parallel to the stair; three thin light stripes along its top edge. The added olive is the same flat matt paint with the same colour and wear as now, lit by the same lamps, so it stays dark away from the lamps. Everything else stays identical to the first photo: the railing, the barrier tape, the broken mounting plate, the torn sheet of paper, the ruler, the yellow markers, the pipes and conduits, the lamps, the chequer plate floor, the light, shadows, camera, framing and grain. Do not copy anything else from the render — it is only a guide for where the paint ends. Add or remove nothing.
```

## Что смотрим в ответах

- Ничего ли не сдвинулось и не пропало (сверяю попиксельно с исходником — пришли файлы).
- Полосы ровные, без «лесенки»; новая краска живёт в свете (не плоская заливка).
- Зерно и резкость как у исходника, лицо кадра не «сглажено».

## N3-3 — результат (09.12, Claude через Claude in Chrome)

Промпт выше, картинки названы по файлам (render загрузился первым). NB поднял оливу и дал три линии, вдоль марша —
параллельно маршу; но весь кадр стал мягче (деления линейки пропали) и сдвинут на ~1 px. Поэтому склейка:
правка совмещена с CF6M2 по полу (ECC, affine), из неё взяты только стены (многоугольники + верхний край по первой
линии оливы), всё остальное — исходник. Скрипт — `design/places/nb3_paint_merge_22-02.py`; файлы —
`case_frames/nb3/N3-3_22-02.jpg` (ответ NB), `N3-3c_22-02_walls.png` (склейка, 2528 × 1696). Ждёт автора.

## N3-4 — площадка без листа (09.12; автор: «комнату принимаем», лист — после документа, T-A)

Лист половины документа (файл 51) вставляется кодом после того, как сделан сам документ: разрыв и раскладка строк
общие для файла 51, 22-02, 22-06 и нижней половины. Поэтому чистая плита: NB убрал лист («remove only the torn
sheet…»), из ответа взят только пол под листом (маска листа + 6 px, совмещение ECC, тон по кольцу вокруг).
Опора для вставки — контур прежнего листа: `design/places/nb3/22-02_sheet_contour.json` (кадр 2528 × 1696),
маска и вырезка — `case_frames/nb3/22-02_sheet_mask.png`, `22-02_sheet_ref_outline.png`; перспективу пола даёт угольник
(известные длины плеч). Файлы: `N3-4_22-02_nosheet.jpg` (ответ NB), `N3-4c_22-02_nosheet.png` (склейка) → апскейл.
**Урок:** папку «Загрузки» делят сессии — брать файл по точному времени ответа и смотреть его, а не «последний».
