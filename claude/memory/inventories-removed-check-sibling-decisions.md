---
name: inventories-removed-check-sibling-decisions
description: Описи бюро сняты решением автора 13.12 (остаётся только лист 27); перед предложением «что дальше» смотреть свежие решения в ветках соседних сессий
metadata:
  type: project
---

13.12.2026 автор в сессии TECH решил: «максимально уберём всё, что не нужно… оставить опись насчёт ключей». Описи бюро (04, 25, 26, 28, 29, 39, 40–46) не делать; остаётся лист 27. Личные вещи игрок достаёт сам: короб → пакет → лоток → вещь в руках, вещи крутятся ([[everything-in-hands-turns]]).

**Why:** сессия VOICE через час предложила автору сделать описи 39–46, потому что решение лежало только в ветке TECH (`design/documents/tech/00_inventories.md`, `40-46_belongings_mechanic.md`), а в main и в `design/ASSET_STATUS.md` его не было.

**How to apply:** прежде чем предлагать следующий материал, проверить `git log --all --since="2 days ago"` и файлы ветки TECH, а не только main. См. также [[document-purpose-line]], [[no-relaying-other-sessions]].
