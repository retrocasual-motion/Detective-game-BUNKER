# Рукописный текст через NB3 (проба 10.12.2026)

Автор 10.12: «реалистичный текст, написанный от руки — может NB3 чётко текст не потерять и сделать от руки?»
Проба на резолюции Адама в акте 11 (канон A-192, слово в слово). Если выйдет — рукой NB3 заменяем черновые шрифты
(ART-38) на листах: вынуть чернила (`sig_extract.py --box`), перекрасить в пасту листа, поставить `<img>` в вёрстку.

Картинка 1 — подпись Адама SIG-A2 ряд 3 (`signatures/adam_full_A2-3.png` на белом): почерк тот же.
Настройки AI Studio: System instructions пусто, Images only, Aspect 4:3, 2K, Thinking High, поиск выкл.

## HW-A1 — Адам, резолюция акта 11

```
HW-A1. Image 1 is the real signature of a man. Make a flat scan of a plain white office sheet with his handwriting in the same blue ballpoint pen, written by the same hand as the signature in Image 1: the same slant, letter shapes, speed and pressure. Write three separate versions of the same short note, one under another, lots of empty space between them. Each version is exactly two lines, written in Russian, letter for letter:
line 1: Отклонено. Маршрут эвакуации не менять.
line 2: Укрепить.
Every letter and punctuation mark must be exactly as given, all words fully readable; no extra or missing letters, no corrections. He is a 47-year-old American director of a research program, controlled and precise; he writes this decision quickly and firmly, pressing hard, the way a busy manager writes a resolution on a form: compact practiced Cyrillic cursive with a slight forward slant, not calligraphy, not a font. Natural ballpoint ink: pressure changes, thin tapered starts and ends, heavier downstrokes, tiny ink blobs where the pen paused. Line 1 about 13 cm wide. Nothing else on the paper: no ruled lines, no printed text, no signature, no numbers, no labels, no other words.
```

## HW-A2 — то же, быстрее и неровнее (в том же чате, после HW-A1)

```
HW-A2. Good, the text is exactly right - keep it letter for letter. Now make a new flat scan of a plain white office sheet with the same note written three more times by the same man, the same hand as the signature in Image 1, and this time the three versions must clearly differ from each other and from the previous image, like three real resolutions he wrote on different days. All three: faster and less tidy than before, not school copybook cursive - a confident adult hand in a hurry; letters slightly uneven in size, some joins skipped, the slant a little stronger, the ends of words trailing off; firm pressure, so the line is darker and a bit thicker on downstrokes, with tiny ink blobs where the pen paused. No line under the letter ш. Still every word fully readable: line 1: Отклонено. Маршрут эвакуации не менять. line 2: Укрепить. Same blue ballpoint, same size. Nothing else on the paper: no ruled lines, no printed text, no signature, no numbers, no labels.
```

## Итог пробы (10.12)

- **Текст NB3 не потерял**: все 6 вариантов (HW-A1 ×3, HW-A2 ×3) — буква в букву, с точками. HW-A1 — аккуратная
  школьная пропись, черта под «ш», три варианта почти копии; HW-A2 — быстрее, неровнее, живее, текст тот же.
- Кадры: `bunker-media/probes/doc_aging/hand/nb3_HW-A1_1.jpg`, `nb3_HW-A2_1.jpg`.
- Вставка: `hand_extract.py` (строки варианта делятся по связным пятнам — хвосты «р», «у» не режутся), ряд 1 HW-A2
  → `hand/adam_res_A2-1_{1,2}.png`, в вёрстке акта 11 — `<img class="sig hw">` (ширина 415 / 93 px CSS), `#font=1` —
  прежний шрифт. Проба листа — `11/v307/act11_hw.png`; итог `11/final` не тронут до выбора автора.
- Что помогает держать текст (документация Google к Nano Banana / Gemini image): точный текст в кавычках, язык назван,
  короткие строки, «letter for letter»; русский в списке поддерживаемых языков у модели Pro. Наше дополнение: правка
  в том же чате («the text is exactly right — keep it») держит текст и меняет только почерк.
