# Срез на 19.12.2026

До открытия [PR Астры №248](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/248) сверены GitHub main 35ea0062 и семь открытых PR ниже. Это исходный срез, текущий статус проверяй на GitHub. В основном каталоге Claude остался 249dbc15 на claude/visual-run. Отличие от main — только .planning/2026-12-11-visual-run/progress.md и claude/WHERE_WE_STOPPED.md. Сохранить сведения об итогах CI и #240 при следующей общей записи. Не воскрешать этап 6 из архива 14 декабря. #240 слит, первый прогон включая этап 15 в main. Действующие ориентиры в main — A-334, ART-170, T-63. Пакет игрока v3.6 и загружаемая игрой версия могут различаться.

| PR | Ветка | SHA | GitHub допускает слияние на момент сверки |
|---|---|---|---|
| [#247](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/247) | claude/relaxed-mestorf-28b179 | 3a1728b1 | да |
| [#246](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/246) | claude/voice-questionnaires | f745c950 | да |
| [#244](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/244) | claude/vscode-run-2 | b9496d23 | да |
| [#239](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/239) | claude/docs-web-038cd1 | b5e6263f | конфликт |
| [#232](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/232) | claude/restore-rufus-2026-12-14 | ae4dfb32 | конфликт |
| [#209](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/209) | claude/p22-vaultline-sign | 649a9d28 | конфликт |
| [#186](https://github.com/retrocasual-motion/Detective-game-BUNKER/pull/186) | dev/rv-w7e | 2568453e | конфликт |

**До продолжения**

- В game/docs/DECISIONS.md уже на main два значения ST-1 (стек 06.11 и сайты 19.11), а T-9 про субтитры повторён в двух разделах. Указывай дату и раздел. Это исторические записи. Не переписывать их автоматически. При --decisions ожидается ненулевой код до снятия неоднозначностей.

- #239 содержит более поздний VAULTLINE S1 помимо ранних проб. #246 меняет папку 28 и короб 29 (A-336). Обе ветки используют ART-173. Сначала сверить версии, выбрать свободный номер и обновить ссылки только в согласованной ветке. Слияние любой изменит результат проверки остальных. Проверить A-335 в WEB и содержание #246 до выдачи нового номера.
- #244 содержит задания второго прогона. Условия в карточке [разработки](sessions/DEVELOPMENT.md). #247 — предложение по сокращению, согласовать с автором с учётом #246. 126 файлов пакета не равны 126 уликам.
- #209 содержит работы по Лее и персонажам. Перед переносом проверить A-313, ART-156 и более свежие версии. #186 — старая сводка. #232 — инструкция переустановки. Не закрывать и не запускать их самостоятельно.
- За пределами списка PR есть работа в claude/docs-tech-5b3f12 (3b44fff7, Харт) и claude/desk-handoff (7a70ac36, эпилог). Причина проверять и ветки без PR. Работа по карте #200 уже слита.
- В исходных 22 рабочих копиях найдены 20 неотслеживаемых результатов тестов в BUNKER-visual-e2e и два JPG s51 в bunker-places-582cd8. Не публиковать их автоматически. BUNKER-review на 2568453e сильно отстаёт. Внешняя медиабиблиотека общая.

Перед использованием повтори сверку. Команда `python -X utf8 codex/tools/check.py --decisions` сравнивает локальные ссылки Git. Текущий статус, закрытие PR и разрешение автора устанавливаются отдельно.
