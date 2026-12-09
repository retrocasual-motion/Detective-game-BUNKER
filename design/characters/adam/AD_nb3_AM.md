# Адам, ролик 01: средний план заново в Nano Banana 3 (AM-…)

09.12.2026. Автор посмотрел апскейл всех кадров роликов: принят у всех, кроме Адама. Про Адама: «нейрослопно
немножко выглядит… может, перегенерировал бы в Nano Banana 3».

**Что не так в `AD_IS_M_1_c` (проверка крупно):**
- на лбу вертикальная вмятина от переносицы почти до волос (запрет [[no-glabella-dent]]);
- кожа «нарисованная»: мазки и пятна вместо фактуры, волосы слиты в массу;
- поза манекена: всё симметрично, руки растопырены на бёдрах, плечи подняты;
- рубашка без фактуры ткани, воротник не на пуговицах (по паспорту — оксфорд с воротником на пуговицах).

**Как снимаем:** способ Леи RC-1 (`INTERVIEW_SET.md`, п. 2 «с 04.12»). Картинка 1 — якорь лица, картинка 2 — плита,
уменьшенная до 800 пикс. («только набросок места»), картинка 3 — тело в одежде дня. Потом размер головы и высота глаз —
по `SCALE.md` (зрачки 75 ± 3 на 1920, глаза на y ≈ 203), цвет стены — кодом по плите, апскейл SeedVR2 1:1, сила 60 %.

**Картинки** (в `.preview/adam_nb3/`): `AM_img1_face.jpg` ← `sheet_v1/AD_anchor_v3`, `AM_img2_place.jpg` ←
`interview_set/v1/IS_M_window_empty`, `AM_img3_body.jpg` ← `sheet_v1/AD_body_front_shirt_v3p`.

**AI Studio:** System instructions пусто, Images only, Aspect 16:9, 2K, Thinking High, Google Search и Image search выкл.

## AM-1

```
AM-1 (label for the list only, do not draw it). Real unretouched photograph, shot on a full-frame camera with a 50 mm lens at f/5.6 on a tripod, RAW file, true detail everywhere from hair to knees, fine natural sensor grain. The man from Image 1 (exactly his face, glasses, hair, eyes and age) sits on a chair, waiting for a recorded interview to start in an office in 2009. Image 2 is only a small sketch of the place: the same framing, the same plain grey office wall and the same grey upholstered guest chair with a thin black frame and no armrests, standing in the same spot; photograph this place anew with real texture. Image 3 shows his body and clothes. Horizontal medium shot from the front, the camera at chest height; he is in the middle, seen from the top of the head down to just below the knees, a lot of empty wall on both sides; his head, chin to crown, is about 23 percent of the picture height and there is some wall above it. He looks straight into the lens through his glasses, head level, a calm, slightly tired, attentive look, mouth a straight closed line.
POSE: he sits the way real people sit, upright, his back against the chair, shoulders relaxed and not quite even, knees a little apart. Both hands rest loosely on his thighs near the knees, palms down, fingers together and relaxed, the left hand a little further forward than the right, real anatomy, five fingers each. Lean 183 cm, 74 kg: narrow waist, no belly, long arms.
CLOTHES, ordinary and lived in: a light-to-medium grey cotton oxford shirt with a button-down collar (small buttons at the collar tips), visible oxford weave, soft creases at the elbows and around the waist where he sits, sleeves down and buttoned at the wrists, one empty chest pocket; dark grey wool trousers with visible texture and natural creases at the hips and knees; a plain black leather belt.
FACE AND SKIN of a real 47-year-old man: natural skin texture on the nose and cheeks, a slightly uneven complexion, a few faint light freckles and sun spots on the forehead, crow's feet, a few thin horizontal lines on the forehead. The forehead between and above the eyebrows is smooth: no vertical groove, crease or dent there. Shaved this morning, stubble barely visible. Short salt-and-pepper hair, greyer at the temples, real separate strands. Thin dull-silver half-rim glasses as in Image 1: metal on top, a thin clear line below, narrow rectangular lenses, sitting slightly low on the nose.
LIGHT: one large soft light from the front left, outside the frame; no lamp and no window in the picture; gentle natural shadows on the right side of the face, under the arms, in the folds and a faint soft one on the wall. Neutral true colours, not purple, not pink.
Not an illustration, not 3D, no airbrushing, no smoothing, no beauty filter. No watch, ring, keys, pen, tie, badge, coat, text or logos.
```

## AM-1 — итог (09.12, AI Studio 2:27 PM, `adam/interview_nb3/AM-1.jpg`)
Лицо живое, вмятины на лбу нет, руки и рубашка настоящие. Но голова мелкая: зрачки 66 точек на 1920 (норма 75 ± 3), глаза на y 230 (нужно 203), сиденье на 1040 (нужно 987). Голова мала относительно тела на ~15 %, сдвигом не лечится → AM-2.

## AM-2

```
AM-2 (label for the list only, do not draw it). Real unretouched photograph, shot on a full-frame camera with a 50 mm lens at f/5.6 on a tripod, RAW file, true detail everywhere from hair to knees, fine natural sensor grain. The man from Image 1 (exactly his face, glasses, hair, eyes and age) sits on a chair, waiting for a recorded interview to start in an office in 2009. Image 2 is only a small sketch of the place: the same framing, the same plain grey office wall and the same grey upholstered guest chair with a thin black frame and no armrests, standing in the same spot; photograph this place anew with real texture. Image 3 shows his body and clothes. Horizontal medium shot from the front, the camera at chest height; he is in the middle, seen from the top of the head down to just below the knees, a lot of empty wall on both sides; his head is in natural proportion to his body, not small: chin to crown it is 26 percent of the picture height; his eyes are 19 percent of the picture height below the top edge; the chair seat is at 91 percent of the picture height, just above the bottom edge. He looks straight into the lens through his glasses, head level, a calm, slightly tired, attentive look, mouth a straight closed line.
POSE: he sits the way real people sit, upright, his back against the chair, shoulders relaxed and not quite even, knees a little apart. Both hands rest loosely on his thighs near the knees, palms down, fingers together and relaxed, the left hand a little further forward than the right, real anatomy, five fingers each. Lean 183 cm, 74 kg: narrow waist, no belly, long arms.
CLOTHES, ordinary and lived in: a light-to-medium grey cotton oxford shirt with a button-down collar (small buttons at the collar tips), visible oxford weave, soft creases at the elbows and around the waist where he sits, sleeves down and buttoned at the wrists, one empty chest pocket; dark grey wool trousers with visible texture and natural creases at the hips and knees; a plain black leather belt.
FACE AND SKIN of a real 47-year-old man: natural skin texture on the nose and cheeks, a slightly uneven complexion, a few faint light freckles and sun spots on the forehead, crow's feet, a few thin horizontal lines on the forehead. The forehead between and above the eyebrows is smooth: no vertical groove, crease or dent there. Shaved this morning, stubble barely visible. Short salt-and-pepper hair, greyer at the temples, real separate strands. Thin dull-silver half-rim glasses as in Image 1: metal on top, a thin clear line below, narrow rectangular lenses, sitting slightly low on the nose.
LIGHT: one large soft light from the front left, outside the frame; no lamp and no window in the picture; gentle natural shadows on the right side of the face, under the arms, in the folds and a faint soft one on the wall. Neutral true colours, not purple, not pink.
Not an illustration, not 3D, no airbrushing, no smoothing, no beauty filter. No watch, ring, keys, pen, tie, badge, coat, text or logos.
```

## AM-2 — итог (09.12, 2:31 PM, `adam/interview_nb3/AM-2.jpg`)
Лицо то же, зрачки 70 точек — ближе к норме. Доведено кодом `finish_nb3.py`: кадр ближе на 7 % (зрачки 75, глаза на y 203),
цвет стены по плите, SeedVR2 до 5504 × 3072 на силе 60 %, затёртость на стене слева убрана.
Итог — `interview_nb3/AD_IS_M_v2.png` (+`_1080`). **Принят автором 09.12** («гораздо лучше, мне нравится»). Оговорки: на брюках у колен диагональные
полоски-складки, тонкая вертикальная складка над переносицей (лёгкая, как в паспорте, не вмятина).
