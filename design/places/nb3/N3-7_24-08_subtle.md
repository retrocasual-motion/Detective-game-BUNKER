# N3-7 — 24-08: глубина «чуть-чуть» (после N3-6)

N3-6 (`bunker-media/case_frames/nb3/N3-6_24-08.png`) — перебор. Автор: слишком темно и контрастно, вспышка не
читается, непонятно, откуда ровный свет на ближней половине ковра; стены грязные (тёмные потёки).
Замер (0–255): дальняя стена 129 → 52, свод 106 → 38, правая стена 124 → 67, ковёр у камеры 143 → 128.
Ошибка промпта N3-6: «room is actually dim», «warm darkness», «deep shadow» — модель исполнила буквально.
Цель N3-7: дальняя стена ≈ 100–110 (на треть темнее N3-5, а не в 2,5 раза), ковёр как был, вспышка видна
(блики, тонкая жёсткая тень за вещами), спад — плавный градиент снизу вверх, без ровной полосы; стены чистые.

- **N3-7a** — новый чат, одна картинка: результат N3-5 (`.preview/nb3/N3-7_ref_N3-5.png`). Настройки как у N3-5.
- **N3-7b** — в том же чате, где N3-6: «вернись к первому снимку и сделай треть той правки».

```
N3-7a. This is a finished photo of an office in an underground shelter. Keep everything exactly as it is — camera, framing, room, furniture, every object, colours, textures and grain. Make only a subtle change to the light, about 15–20 percent, to give the room a little more depth:
- The light is the camera's built-in flash, fired straight on. Keep it clearly readable: the travel bag and the near rug stay as bright as now, with small crisp flash highlights, and every object keeps a thin hard flash shadow just behind it.
- The flash falls off smoothly with distance — a gradual gradient from the bottom of the frame up to the far wall, never a flat band: the desk is a little dimmer than the near rug; the far wall and the top of the vault are about one third darker than now, still clearly visible with their colour and detail.
- The brass desk lamp adds a small warm glow on the desk top around its base; the wall lamp adds a soft warm patch on the wall and vault right around it. Both are gentle, not spotlights.
- Corners and the space under the desk only slightly darker; contrast only slightly higher than now; overall brightness almost the same as now.
- Walls and vault stay clean and evenly painted, with only faint wear near the floor: no dark stains, smudges, damp patches or dirt marks.
Natural colours, no film-look grading, no haze.
```

```
N3-7b. That went too far: the photo is now too dark and too contrasty, the flash no longer reads, and the walls got dirty. Go back to the first photo of this chat and apply only about a third of that change, keeping everything else identical:
- The light is the camera's built-in flash, fired straight on. Keep it clearly readable: the travel bag and the near rug as bright as in the first photo, with small crisp flash highlights, and a thin hard flash shadow just behind every object.
- The flash falls off smoothly with distance — a gradual gradient from the bottom of the frame up to the far wall, never a flat band: the far wall and the top of the vault about one third darker than in the first photo, still clearly visible with their colour and detail.
- The desk lamp adds only a small warm glow on the desk top; the wall lamp a soft warm patch right around it.
- Walls and vault clean and evenly painted, only faint wear near the floor: no dark stains, smudges, damp patches or dirt marks.
Natural colours, no film-look grading, no haze.
```
