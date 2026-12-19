# Навыки Астры

21 адаптер исходных методик и 6 отдельных процессов. В новом чате используй обычное описание или явно укажи имя навыка. При отсутствии в списке открой файл по ссылке. Нужны только профильные файлы. Назначение роли не запускает другие чаты и не переносит права из Claude.

| Навык | Когда использовать | Способ |
|---|---|---|
| [bunker-detective-orchestrator](../.agents/skills/bunker-detective-orchestrator/SKILL.md) | выбор режима работы с уликой, подозреваемым или расследованием | методика |
| [bunker-detective-architect](../.agents/skills/bunker-detective-architect/SKILL.md) | проектирование улики, мотива, алиби или ложного следа | методика |
| [bunker-detective-auditor](../.agents/skills/bunker-detective-auditor/SKILL.md) | поиск логических дыр, ранней разгадки и утечек в пакете игрока | отчёт, проверять изоляцию |
| [bunker-detective-playtester](../.agents/skills/bunker-detective-playtester/SKILL.md) | явная команда провести слепой плейтест завершённой итерации | только явно |
| [bunker-live-speech](../.agents/skills/bunker-live-speech/SKILL.md) | текст от лица персонажа, жанровая речь, проверка человечности и слепая проба | методика |
| [bunker-art-bible](../.agents/skills/bunker-art-bible/SKILL.md) | художественный стиль, свет, облик людей, места и стандарты медиа | методика |
| [bunker-character-management](../.agents/skills/bunker-character-management/SKILL.md) | проверка биографии, отношений и знаний персонажей | своды 01–04 |
| [bunker-assumption-challenger](../.agents/skills/bunker-assumption-challenger/SKILL.md) | критическая проверка спорного допущения или авторской гипотезы | методика |
| [bunker-feedback-triage](../.agents/skills/bunker-feedback-triage/SKILL.md) | разбор полученных отзывов тестеров | своды 01–04 |
| [bunker-genre-craft](../.agents/skills/bunker-genre-craft/SKILL.md) | ожидания игрока от детективного жанра | своды 01–04 |
| [bunker-plot-structure](../.agents/skills/bunker-plot-structure/SKILL.md) | порядок открытия фактов, темп и линии расследования | своды 01–04 |
| [bunker-reader-panel](../.agents/skills/bunker-reader-panel/SKILL.md) | только явно запрошенная имитация читательских реакций | только явно |
| [bunker-research](../.agents/skills/bunker-research/SKILL.md) | исторические образцы и проверка достоверности предмета или документа | своды 01–04 |
| [bunker-revision-continuity](../.agents/skills/bunker-revision-continuity/SKILL.md) | проверка последствий уже выбранной правки | своды 01–04 |
| [bunker-scene-craft](../.agents/skills/bunker-scene-craft/SKILL.md) | построение эпизода, разговора или сцены записи | своды 01–04 |
| [bunker-self-eval](../.agents/skills/bunker-self-eval/SKILL.md) | самооценка завершённой работы по запросу | методика |
| [bunker-story-maintenance](../.agents/skills/bunker-story-maintenance/SKILL.md) | сверка и пакетное обновление сводов по принятому решению | своды 01–04 |
| [bunker-theme-craft](../.agents/skills/bunker-theme-craft/SKILL.md) | анализ темы и смысловых повторов | своды 01–04 |
| [bunker-voice-style](../.agents/skills/bunker-voice-style/SKILL.md) | сопоставление авторских стилей и речевых регистров | своды 01–04 |
| [bunker-webapp-testing](../.agents/skills/bunker-webapp-testing/SKILL.md) | ручные и автоматизированные проверки интерфейса игры | методика |
| [bunker-worldbuilding](../.agents/skills/bunker-worldbuilding/SKILL.md) | проверка правдоподобия мира, учреждений и технологий 2009 года | своды 01–04 |
| [bunker-documents](../.agents/skills/bunker-documents/SKILL.md) | TECH, сборка листа, рукопись и карты рельефа | проектный процесс |
| [bunker-web](../.agents/skills/bunker-web/SKILL.md) | макеты сайтов дела, почты, ОС и экранов устройств | проектный процесс |
| [bunker-desk](../.agents/skills/bunker-desk/SKILL.md) | полная и лёгкая версия комнаты, свет и запекание | проектный процесс |
| [bunker-props](../.agents/skills/bunker-props/SKILL.md) | изготовление модели предмета, текстуры, анимации в руках | проектный процесс |
| [bunker-development](../.agents/skills/bunker-development/SKILL.md) | программирование в VS Code, условия прогона, подключение материалов | проектный процесс |
| [bunker-handoff](../.agents/skills/bunker-handoff/SKILL.md) | сверка состояния и передача между Claude и Астрой | проектный процесс |

Оригиналы в .claude/skills читаются без изменений. Проверка speech_check.py работает локально. Не использовать story.js для этой структуры. playtest.py зависит от отдельного запуска Claude. Самооценка не является независимым аудитом. Автоматической записи оценок и запуска плагинов Claude нет.
