# Апскейл финальных кадров (09.12) — проба

Цель: кадры эксперта (D300) до родного размера ≈ 4288 × 2848 (сейчас 2000 × 1333), игрок увеличивает фото.
Подписи на пластыре и любой текст — накладываются ПОСЛЕ апскейла. После апскейла — снова проверка по канону крупно
(апскейлер дорисовывает: буквы на бирках, «мыло» стен и пола). В конце лёгкий шум матрицы.

Пробы на 39-1 без подписей (`nb3/N3-20c_39-1.png`):
- **UP-A локально:** SeedVR2 (ComfyUI, узел ComfyUI-SeedVR2_VideoUpscaler) — однопроходная диффузионная модель, по
  обзорам 2026 лучший баланс верности и реализма; RTX 5090 32 ГБ тянет 7B. Скачивание — только после «да» автора.
- **UP-B AI Studio:** Nano Banana, вывод 4K, промпт N3-21 (новый чат).

```
N3-21. Upscale this photograph to 4K resolution. Do not change anything: the same camera, framing, composition, every object, its shape, position and colour, the light, the shadows and the reflections. Only add the fine real detail a sharp 12-megapixel 2009 digital SLR would capture — the texture of the painted plaster and concrete, the speckle of the vinyl floor, the metal and glass edges, the fabric of the chair, the paper on the desk — with natural, slightly soft lens rendering and faint sensor grain, not over-sharpened and not smoothed. The blank white tape strips and the red key tags stay blank.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**UP-B результат (09.12):** файл из Загрузок 4992 × 3328 → `bunker-media/case_frames/upscale/UPB_39-1_nb4k.png`.
В 100 %: ✅ состав кадра не сдвинут; щит — 5 ключей, крючок 3 пуст, пластырь и бирки чистые, резко и правдоподобно;
✅ стол, клавиатура, кружка, лоток — чётче; ⚠️ общий «HDR»: перешарп, ореолы по кромкам дерева, свод контрастнее;
❌ пол в 100 % «акварельный» — пятна-мазки и царапины, фактура рисованная. Ткань стула стала клетчатой — допустимо.
Ждём UP-A (SeedVR2 7B качается ≈ 1 ч, 15,3 ГБ) — сравнение на тех же участках.

**Вопрос автора (09.12): не держит ли «ничего не меняй» мягкость 2K?** В документации Google об этом нет: там только
размеры вывода (1K по умолчанию, 2K, 4K) и что у части моделей 2K/4K иногда сбрасывается в 1K. Как модель решает,
сколько деталей перенести из присланной картинки, не описано. Гипотеза автора правдоподобна: в N3-21 стояло «do not
change anything» и «same texture», и мазки пола — это пятна исходника, перерисованные крупно. Проба N3-22: те же вещи,
место и свет, но поверхности прямо велено рисовать заново, а мягкость и пятна исходника не копировать.

```
N3-22. Re-photograph this exact room at full 4K resolution as a fresh, sharp 2009 digital SLR photograph. Keep the layout exactly: the camera position, framing, every object, its shape, place and colour, the light and the shadows. But do not copy the softness, blur or blotchy texture of this low-resolution image — render every surface anew with real fine detail: the floor is plain light-grey vinyl sheet with a fine, even speckle and a soft matt sheen, no smears and no scratches; the walls are painted plaster with fine roller texture and pores, clean; crisp wood grain on the desk, real fabric on the chair, sharp metal and glass edges. Natural lens rendering, faint sensor grain, not over-sharpened, no halos. The key board keeps five keys on red tags, the third hook of the top row empty; the white tape strips and the red tags stay blank.
Still a real 2009 photograph: no readable text, no logos, no people, nothing else added.
```

**UP-A результат (09.12): SeedVR2 7B fp16, 4272 × 2848, ≈ 1 мин на кадр на RTX 5090.** Сравнение в 100 % с исходником и
UP-B (`.preview/nb3/UP3_*.png`): ✅ верен исходнику, без ореолов и «HDR»; пол — настоящий крап винила и мелкие следы,
не мазки; стены — штукатурка с порами; щит — 5 ключей, крючок 3 пуст, пластырь и бирки чистые; стол, клавиатура, ткань
стула — естественно. ⚠️ на упаковках в шкафу появились буквоподобные строки — на общем плане не читаются, но при
увеличении это «псевдотекст» (как и у UP-B). **Выбор: UP-A для всех кадров эксперта.** Порядок: финальная правка в
2K → SeedVR2 (`--resolution 2848 --max_resolution 4288`, 7B fp16, color_correction lab) → наложение текста → проверка по
канону в 100 %. Команда — `inference_cli.py` в `D:/AI/ComfyUI_windows_portable/ComfyUI/custom_nodes/ComfyUI-SeedVR2_VideoUpscaler`.
N3-22 (перерисовка в 4K) — не нужен, если автор не захочет сравнить.
