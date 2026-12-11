# Источники project skills

В этой папке лежат 15 skills, скопированных из upstream-репозиториев по одному
(не целыми наборами), 1 skill, переписанный по upstream (`art-bible`, для дизайна —
`design/`), и 4 собственных skill проекта (раздел ниже). Четыре источника
распространяются по лицензии MIT, anthropics/skills — по Apache 2.0; текст лицензии
лежит в каждой папке skill (`LICENSE` или `LICENSE.txt`).

Planning with Files, Superpowers и Context7 сюда не копируются: они подключены как
плагины (`.claude/settings.json`; Planning with Files — ещё и в setup script облачной
среды). Список инструментов разработки игры — `game/docs/STACK.md`, раздел 13.

## danjdewhurst/story-skills

- Репозиторий: https://github.com/danjdewhurst/story-skills
- Коммит: `57121ee512c6d4218a285c6991193347944f31b0` (2026-10-20, версия набора 0.24.0)
- Лицензия: MIT, © 2026 Daniel Dewhurst
- Путь в upstream: `skills/<name>/`

| Skill | Изменения |
|---|---|
| story-maintenance | без изменений (включая bundled CLI `scripts/story.js`) |
| character-management | без изменений |
| worldbuilding | без изменений |
| plot-structure | без изменений |
| theme-craft | без изменений |
| genre-craft | без изменений |
| scene-craft | без изменений |
| voice-style | без изменений |
| revision-continuity | без изменений |
| research | без изменений |
| reader-panel | добавлено `disable-model-invocation: true` во frontmatter: запуск только командой `/reader-panel` |
| feedback-triage | без изменений |

Не установлены (есть в наборе, но не нужны): adaptation, chapter-writing,
discovery-drafting, editorial-review, interactive-fiction, line-editing,
premise-workshop, publishing, series-continuity, story-init, submission,
verse-craft. Тексты skills иногда ссылаются на них («use line-editing»):
это просто подсказки upstream, таких skills здесь нет.

## alirezarezvani/claude-skills

- Репозиторий: https://github.com/alirezarezvani/claude-skills
- Коммит: `6d2f02ea077eead1bee5411a31bcc6db5a11a70c` (2026-10-23)
- Лицензия: MIT, © 2025 Alireza Rezvani
- Путь в upstream: `engineering/skills/self-eval/`

| Skill | Изменения |
|---|---|
| self-eval | без изменений |

## alirezarezvani/claude-cto-team

`assumption-challenger` в репозитории `alirezarezvani/claude-skills` нет ни в
одной ветке и ни в одном коммите истории. Skill с этим именем есть у того же
автора в соседнем репозитории, откуда он и взят.

- Репозиторий: https://github.com/alirezarezvani/claude-cto-team
- Коммит: `a5bbb788bab6009269f68ae19ff11eeb0e914a26` (2025-12-18)
- Лицензия: MIT, © 2025 Alireza Rezvani
- Путь в upstream: `skills/assumption-challenger/`

| Skill | Изменения |
|---|---|
| assumption-challenger | заменено только поле `description` во frontmatter. Исходное: «Identify and challenge implicit assumptions in plans, proposals, and technical decisions. Use when strategic-cto-mentor needs to surface hidden assumptions and wishful thinking before they become costly mistakes.» Оно привязывало skill к отсутствующему здесь `strategic-cto-mentor`, и Claude не вызывал бы его для сюжета. Тело skill не менялось. Ссылка на `wishful-thinking-patterns.md` битая уже в upstream (файла там нет). |

## anthropics/skills

`webapp-testing` в upstream входит только в плагин `example-skills` вместе с 11
посторонними skills (рисование, гифки, бренд и т. п.). Чтобы не ставить лишнее
(`game/docs/STACK.md`, раздел 13: «берём минимум»), skill скопирован отдельно.

- Репозиторий: https://github.com/anthropics/skills
- Коммит: `2c5958ecac7cee2b583967a2c4981d0f4a75c579` (2026-11-06)
- Лицензия: Apache 2.0, © Anthropic (`LICENSE.txt` в папке skill)
- Путь в upstream: `skills/webapp-testing/`

| Skill | Изменения |
|---|---|
| webapp-testing | без изменений. Для разработки игры (`game/`), не для сюжета |

## Donchitos/Claude-Code-Game-Studios

Из набора взят только skill `art-bible`, и то не файлами: исходный skill завязан на
фреймворк набора (хуки, конфиги, агенты, папки `design/gdd/`) и в этом репозитории не
запустится. Его шаблон и «линза арт-директора» переписаны под архив дела.

- Репозиторий: https://github.com/Donchitos/Claude-Code-Game-Studios
- Коммит: `abc0de79d6ceb0b5d7aa693945849b3937afbe6a` (2026-11-10)
- Лицензия: MIT, © 2026 Donchitos (`LICENSE` в папке skill)
- Пути в upstream: `.claude/skills/art-bible/SKILL.md`, `.claude/docs/templates/art-bible.md`,
  `.claude/skills/art-bible/references/lens-art-director.md`

| Skill | Изменения |
|---|---|
| art-bible | переписан: порядок работы БУНКЕРА (варианты латинскими метками, запись пакетом, PR). Шаблон → `design/art-bible/TEMPLATE.md` (9 разделов → 15: убраны бой, HUD, LOD; добавлены столпы, два мира, носители и камеры, бумага, видео, звук, запреты), линза → `design/art-bible/CHECKS.md` (плюс проверки детективной игры) |

## Как обновить

Склонировать upstream, сверить коммит, скопировать нужную папку поверх
существующей и заново применить изменения из таблиц выше.

## Собственные skills проекта

Написаны для БУНКЕРА, upstream нет: `detective-orchestrator` (с общими правилами в
`detective-orchestrator/shared/`), `detective-architect`, `detective-auditor`,
`detective-playtester` (скрипт `scripts/playtest.py`, игрушечный пакет для
технической проверки `assets/selftest-pack/`). Они опираются на методологию
сводов (`bunker/AGENTS.md`, `bunker/docs/`) и используют skills выше как
строительные блоки, не копируя их текст.

`live-speech` (09.12.2026, решение автора LV-E = E3) — живая речь персонажей без
ИИ-текста: порядок работы, русский справочник признаков, скрипт-проверка
`scripts/speech_check.py` (стандартная библиотека Python, без сети) и слепая проба.
Чужой код не скопирован; идеи взяты из (все MIT, кроме Википедии — CC BY-SA, только
список признаков пересказом): blader/humanizer (процесс правки), hardikpandya/stop-slop
(оценка по осям), ilyautov/humanizer-ru (группы каталога, вычитка «свежим» помощником),
Vladimir-Human/humanizer-ru (проверка стиля по `rules.json`, сверка фактов),
jwynia/agent-skills dialogue (тест двойной работы), wordflowlab/novel-writer-skills
(таблица голосов), haowjy/creative-writing-skills character-sim («как говорит» и «что с
ним сейчас»), Wikipedia «Signs of AI writing». Голоса и принципы — не в skill, а в
`design/documents/voice/`. Готовые humanizer-ы не установлены: на диалоге вредят
(разбор — `design/documents/voice/TOOLS.md`).
