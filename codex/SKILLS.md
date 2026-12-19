# Навыки Астры

21 адаптер исходных методик и 6 отдельных процессов. В новом чате используй обычное описание или явно укажи имя навыка. При отсутствии в списке открой файл по ссылке. Нужны только профильные файлы. Назначение роли не запускает другие чаты и не переносит права из Claude.

| Навык | Когда использовать | Способ |
|---|---|---|
| [bunker-detective-orchestrator](../.agents/skills/bunker-detective-orchestrator/SKILL.md) | выбор режима для смешанной задачи о расследовании, когда неясно, что именно проверять | методика |
| [bunker-detective-architect](../.agents/skills/bunker-detective-architect/SKILL.md) | создание или изменение улики, подозреваемого, мотива, алиби или ложного следа | методика |
| [bunker-detective-auditor](../.agents/skills/bunker-detective-auditor/SKILL.md) | поиск дыр в логике расследования, ранней разгадки и утечек в пакете игрока, только отчёт | отчёт, проверять изоляцию |
| [bunker-detective-playtester](../.agents/skills/bunker-detective-playtester/SKILL.md) | только прямо запрошенный автором слепой плейтест готовой версии | только явно |
| [bunker-live-speech](../.agents/skills/bunker-live-speech/SKILL.md) | тексты персонажей, деловые тексты мира, проверка естественности или слепая проба голоса | методика |
| [bunker-art-bible](../.agents/skills/bunker-art-bible/SKILL.md) | визуальный канон, эталон, облик персонажа, места, фотографии и стиль медиа | методика |
| [bunker-character-management](../.agents/skills/bunker-character-management/SKILL.md) | биография, отношения и знания персонажей по времени события, без изменения внешности | своды 01–04 |
| [bunker-assumption-challenger](../.agents/skills/bunker-assumption-challenger/SKILL.md) | проверка конкретного допущения о знаниях, действиях персонажа или выводе игрока | методика |
| [bunker-feedback-triage](../.agents/skills/bunker-feedback-triage/SKILL.md) | разбор уже полученных отзывов тестеров или отчётов прогонов | своды 01–04 |
| [bunker-genre-craft](../.agents/skills/bunker-genre-craft/SKILL.md) | оценка честности загадки, жанровых ожиданий и ложных следов | своды 01–04 |
| [bunker-plot-structure](../.agents/skills/bunker-plot-structure/SKILL.md) | порядок открытия фактов, темп и нелинейные маршруты расследования | своды 01–04 |
| [bunker-reader-panel](../.agents/skills/bunker-reader-panel/SKILL.md) | только явно запрошенная автором имитация реакций разных читателей на фрагмент | только явно |
| [bunker-research](../.agents/skills/bunker-research/SKILL.md) | проверка внешних фактов, образцов и исторической достоверности документов или предметов | своды 01–04 |
| [bunker-revision-continuity](../.agents/skills/bunker-revision-continuity/SKILL.md) | проверка последствий предложенной или уже внесённой правки канона | своды 01–04 |
| [bunker-scene-craft](../.agents/skills/bunker-scene-craft/SKILL.md) | построение эпизода, разговора или события, запечатлённого на записи | своды 01–04 |
| [bunker-self-eval](../.agents/skills/bunker-self-eval/SKILL.md) | самооценка по просьбе автора и после крупной сюжетной переработки, аудита связности или отчёта плейтеста | методика |
| [bunker-story-maintenance](../.agents/skills/bunker-story-maintenance/SKILL.md) | сборка согласованных правок сводов и журналов БУНКЕРА без Story CLI | своды 01–04 |
| [bunker-theme-craft](../.agents/skills/bunker-theme-craft/SKILL.md) | смысловые повторы, мотивы и тема в действиях героев | своды 01–04 |
| [bunker-voice-style](../.agents/skills/bunker-voice-style/SKILL.md) | сравнение голосов, речевых регистров и стилевых отклонений в нескольких образцах | своды 01–04 |
| [bunker-webapp-testing](../.agents/skills/bunker-webapp-testing/SKILL.md) | техническая проверка интерфейса игры, ручной сценарий или автотест, без слепой игры | методика |
| [bunker-worldbuilding](../.agents/skills/bunker-worldbuilding/SKILL.md) | проверка физической возможности, планировки и правил мира БУНКЕРА в 2009 году | своды 01–04 |
| [bunker-documents](../.agents/skills/bunker-documents/SKILL.md) | форма, паспорт и сборка бумажной улики TECH, рукопись, следы обращения и карты рельефа | проектный процесс |
| [bunker-web](../.agents/skills/bunker-web/SKILL.md) | дизайн сайтов дела, почты, ОС и экранов устройств, без правки игрового кода | проектный процесс |
| [bunker-desk](../.agents/skills/bunker-desk/SKILL.md) | полная и лёгкая 3D-комната, запекание, освещение, зоны действий и переходы | проектный процесс |
| [bunker-props](../.agents/skills/bunker-props/SKILL.md) | форма отдельной 3D-вещи, материалы, анимация в руках и вскрытие упаковки | проектный процесс |
| [bunker-development](../.agents/skills/bunker-development/SKILL.md) | код игры в VS Code, условия Прогона 2, подключение готовых материалов и регрессии | проектный процесс |
| [bunker-handoff](../.agents/skills/bunker-handoff/SKILL.md) | обновление контекста по GitHub, поиск последнего решения или передача между Claude и Астрой | проектный процесс |

## Границы исходных методик

Если задача ясна, бери нужный навык сразу. Ссылки в начале навыка указывают на источники. Карточка даёт состояние линии, методика — детали проверки. Переход по ссылке обратно в карточку не запускает новый цикл. Для совмещённой задачи используй только нужные части по [карте методик](../.claude/skills/detective-orchestrator/shared/skill-map.md). Плейтест и читательская панель требуют прямого поручения автора.

Оригиналы в .claude/skills читаются без изменений. В них пути references и scripts относятся к папке исходной методики. Для CLAUDE_PROJECT_DIR используй корень своей копии. Команды старого окружения не запускай лишь потому, что они приведены в примере. Проверка speech_check.py работает локально. Не использовать story.js для этой структуры. playtest.py зависит от отдельного запуска Claude. Самооценка не является независимым аудитом. Автоматической записи оценок и запуска плагинов Claude нет.
