---
name: nb3-red-box-region-edit
description: Мелкая правка готового кадра — красной рамкой в NB3 и вклейкой только зоны рамки кодом, не переделкой всего кадра
metadata:
  type: feedback
---

Автор 09.12: «давай красной рамкой» — если в кадре не нравится небольшая деталь, не переделывать весь кадр, а указать её.
Порядок: `design/tools/nb_region_edit.py mark` (красная рамка) → кадр в NB3 с промптом «Inside the red rectangle only: …; then remove the red rectangle completely; do not change anything outside it» → `nb_region_edit.py paste` (вклеить в исходник только зону рамки с мягким краем).

**Why:** перегенерация всего кадра ломает уже принятое; NB3 и с рамкой слегка трогает весь кадр (тест T-1: вне рамки до 6,7 уровня), поэтому вклейка обязательна — вне рамки пиксель в пиксель исходник.
**How to apply:** любые точечные правки принятых кадров дела и мест; рамка с запасом, но не задевать соседние вещи со смыслом. Правило — `claude/RULES_FROM_MEMORY.md` §3, `design/CLAUDE.md`. Связано: [[ai-studio-second-account]], [[final-frames-canon-checklist]]
