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
